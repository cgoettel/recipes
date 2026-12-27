"""Errors stay inside the app: a page load that fails gets a page with the site's
header and menu, never bare JSON or text (the fleet rule; ported from cups).

One rule decides: a request asking for `text/html`, and not sent by htmx, is someone
loading a page. Everything else (htmx, `fetch`, probes, scripts) keeps its JSON.

The CSRF and Cloudflare Access middlewares answer before any exception handler runs, so
they call `error_response` themselves. `install` covers the rest.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import structlog
from fastapi.exception_handlers import (
    http_exception_handler,
    request_validation_exception_handler,
)
from fastapi.exceptions import RequestValidationError
from sqlalchemy.exc import SQLAlchemyError
from starlette.exceptions import HTTPException
from starlette.responses import JSONResponse, PlainTextResponse, Response

if TYPE_CHECKING:
    from collections.abc import Mapping

    from fastapi import FastAPI
    from starlette.requests import Request

logger = structlog.get_logger()

Copy = tuple[str, str]

_NOT_FOUND: Copy = ("Not here", "This page doesn’t exist, or it moved.")
_REJECTED: Copy = ("That didn’t work", "Nothing was saved. Go back and try it again.")
_BROKEN: Copy = ("Something broke", "The problem is on the site’s side. Try again in a minute.")
PRIVATE: Copy = (
    "This page is private",
    "It’s the owner’s cook log. Every recipe is open to you, though.",
)
_NO_DATABASE: Copy = (
    "Not right now",
    "The cook log can’t be reached at the moment. The recipes still work.",
)


def wants_page(request: Request) -> bool:
    """True when the browser is loading a page, so a person will read the answer."""
    return "text/html" in request.headers.get("accept", "") and "hx-request" not in request.headers


def error_page(
    request: Request,
    status_code: int,
    *,
    copy: Copy | None = None,
    headers: Mapping[str, str] | None = None,
) -> Response:
    if copy is None:
        if status_code in (404, 405):
            copy = _NOT_FOUND
        elif status_code >= 500:
            copy = _BROKEN
        else:
            copy = _REJECTED
    title, message = copy
    response: Response = request.app.state.templates.TemplateResponse(
        request,
        "error.html",
        {
            "error_title": title,
            "error_message": message,
            "can_retry": status_code >= 500 and request.method == "GET",
        },
        status_code=status_code,
        headers=headers,
    )
    return response


def error_response(
    request: Request, status_code: int, detail: str, *, copy: Copy | None = None
) -> Response:
    """The page for a page load, `{"detail": …}` for everything else."""
    if wants_page(request):
        return error_page(request, status_code, copy=copy)
    return JSONResponse({"detail": detail}, status_code=status_code)


def install(app: FastAPI) -> None:
    # Starlette's HTTPException, not FastAPI's subclass: the router raises the
    # base one for a wrong method.
    @app.exception_handler(HTTPException)
    async def http_error(request: Request, exc: HTTPException) -> Response:
        if exc.status_code < 400 or not wants_page(request):
            return await http_exception_handler(request, exc)
        return error_page(request, exc.status_code, headers=exc.headers)

    @app.exception_handler(RequestValidationError)
    async def validation_error(request: Request, exc: RequestValidationError) -> Response:
        if not wants_page(request):
            return await request_validation_exception_handler(request, exc)
        # On a GET nothing was being saved: the address itself is wrong.
        return error_page(request, 404 if request.method == "GET" else 422)

    @app.exception_handler(SQLAlchemyError)
    async def database_down(request: Request, exc: Exception) -> Response:
        # Only the cook log pages read the database; the recipes never do.
        logger.warning("db.unavailable", path=request.url.path, error=str(exc))
        return error_response(request, 503, "the cook log is unavailable", copy=_NO_DATABASE)

    # Starlette sends this from outside every middleware, then re-raises so the
    # traceback still reaches the log. A security header added by a middleware
    # would have to be set here too; the site has none today.
    @app.exception_handler(Exception)
    async def server_error(request: Request, _exc: Exception) -> Response:
        if not wants_page(request):
            return PlainTextResponse("Internal Server Error", status_code=500)
        return error_page(request, 500)
