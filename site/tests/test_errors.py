"""A failed page load stays inside the site; scripts and htmx keep their JSON (#29).

Every request here names its Accept header: TestClient's default `*/*` only sees the JSON.
"""

from typing import Any

import pytest
from fastapi.testclient import TestClient

from recipes_site import cooklog, counts, search
from recipes_site.app import create_app
from recipes_site.config import Settings

BROWSER = {"Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8"}
HTMX = BROWSER | {"HX-Request": "true"}

# method, path, signed in, status, heading
CASES = [
    ("GET", "/nope", True, 404, "Not here"),
    ("GET", "/breakfast/not-a-recipe", True, 404, "Not here"),
    ("GET", "/moms-recipe-box/cakes/not-a-card", True, 404, "Not here"),
    ("GET", "/static/nope.css", True, 404, "Not here"),
    ("GET", "/me/status", True, 404, "Not here"),  # no slug: a malformed address
    ("POST", "/breakfast/granola", True, 405, "Not here"),
    ("POST", "/me/log", True, 403, "That didn’t work"),  # no CSRF token
    ("GET", "/me", False, 403, "This page is private"),
]


@pytest.fixture(autouse=True)
def _no_database(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(counts, "bump", lambda *_a, **_k: None)


def _client(signed_in: bool = True) -> TestClient:
    return TestClient(create_app(Settings(auth_disabled=signed_in)), raise_server_exceptions=False)


@pytest.mark.parametrize(("method", "path", "signed_in", "status", "heading"), CASES)
def test_a_failed_page_load_stays_in_the_site(
    method: str, path: str, signed_in: bool, status: int, heading: str
) -> None:
    r = _client(signed_in).request(method, path, headers=BROWSER)
    assert r.status_code == status
    assert f'<h1 class="recipe-title">{heading}</h1>' in r.text
    assert 'class="site-header"' in r.text and "Back to all recipes" in r.text


@pytest.mark.parametrize("headers", [{"Accept": "*/*"}, HTMX])
@pytest.mark.parametrize(("method", "path", "signed_in", "status", "heading"), CASES)
def test_scripts_and_htmx_keep_their_json(  # noqa: PLR0913
    method: str,
    path: str,
    signed_in: bool,
    status: int,
    heading: str,  # noqa: ARG001
    headers: dict[str, str],
) -> None:
    r = _client(signed_in).request(method, path, headers=headers)
    # A malformed address reads as a 404 on a page, and as itself to a script.
    assert r.status_code == (422 if path == "/me/status" else status)
    assert "detail" in r.json()


def test_a_wrong_method_keeps_its_allow_header() -> None:
    r = _client().post("/breakfast/granola", headers=BROWSER)
    assert r.headers["allow"] == "GET"


def test_a_crash_stays_in_the_site(monkeypatch: pytest.MonkeyPatch) -> None:
    def boom(*_a: object, **_k: object) -> None:
        raise RuntimeError("secret detail")

    monkeypatch.setattr(search, "parse", boom)
    client = _client()
    page = client.get("/search/ingredients?q=leek", headers=BROWSER)
    assert page.status_code == 500
    assert "Something broke" in page.text and "Try again" in page.text
    assert 'class="site-header"' in page.text and "secret detail" not in page.text
    script = client.get("/search/ingredients?q=leek", headers=HTMX)
    assert script.status_code == 500 and script.text == "Internal Server Error"


def test_a_crash_page_behind_the_proxy_links_https_assets(monkeypatch: pytest.MonkeyPatch) -> None:
    """The scheme comes from uvicorn's --proxy-headers, outside the app, so the
    500 page sees it even though it's sent from outside the app's middlewares."""
    from uvicorn.middleware.proxy_headers import ProxyHeadersMiddleware

    def boom(*_a: object, **_k: object) -> None:
        raise RuntimeError

    monkeypatch.setattr(search, "parse", boom)
    # uvicorn and Starlette type the same ASGI interface differently.
    site: Any = create_app(Settings(auth_disabled=True))
    proxied: Any = ProxyHeadersMiddleware(site, trusted_hosts="*")
    client = TestClient(proxied, raise_server_exceptions=False)
    page = client.get("/search/ingredients", headers=BROWSER | {"X-Forwarded-Proto": "https"})
    assert page.status_code == 500
    assert 'href="https://testserver/static/output.css' in page.text
    assert "http://testserver" not in page.text


def test_an_htmx_request_never_gets_the_outage_page(monkeypatch: pytest.MonkeyPatch) -> None:
    from sqlalchemy.exc import OperationalError

    def boom(*_a: object, **_k: object) -> None:
        raise OperationalError("SELECT 1", {}, Exception("connection refused"))

    monkeypatch.setattr(cooklog, "status", boom)
    r = _client().get("/me/status?slug=breakfast/granola", headers=HTMX)
    assert r.status_code == 503 and r.json() == {"detail": "the cook log is unavailable"}
