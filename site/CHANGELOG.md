# Changelog

The site's running version is the newest header here; CI bakes it into the image.

## v0.9.9 (2026-12-27)

- Every error stays inside the site (#29). A wrong address, a rejected request or a crash now shows a page with the header and menu, instead of bare JSON or text. Scripts still get JSON, 404s included.
- A search or cook-log request that fails shows a short notice at the top of the screen saying what failed. A cook that didn't log keeps its note, so you can sign in again and log it.

## v0.9.8 (2026-10-28)

- Searching hides the category chips, so on a phone the results sit right under the box instead of below a wall of chips. The hint line under the search box is gone, and "By name" is a full section heading with its count ("none" when no name matches), like the ingredient groups.

## v0.9.7 (2026-10-28)

- Times in a recipe's steps are tap-to-start timers (#25). "Bake 30–35 minutes" gets a button; tap it and it counts down in place, with every running timer in a tray along the bottom of the screen (pause, cancel). A range checks in at its low end ("Check it now"), then shows how much of the range is left; "2 more minutes" snoozes. The alert is visual only, with no sound or vibration. Timers survive a reload or a locked phone, and "Start over" clears them.
- A step is now a `div` (so the timer buttons inside it are valid HTML), and its number is the button that checks it off for keyboards and screen readers. A tap anywhere on the step still works.

## v0.9.6 (2026-10-28)

- The index search also looks in the ingredients (#20). Type "leek" and, under any name matches, you get every recipe that uses leeks, with the line it's on. Separate several with commas ("leeks, cream") and the recipes using the most of them come first. Matching takes whole words and ignores plurals, so "cream" finds sour cream but not creamy. Nothing is stored.
- The shopping list folds a few more plurals (peaches, radishes, boxes), so they merge with their singular.

## v0.9.5 (2026-10-26)

- The site counts recipes added to a shopping list (#24), an anonymous total like views and scales, and `/me` lists the most added. A re-add at another scale doesn't count twice.

## v0.9.4 (2026-10-26)

- The shopping list's staples live in `staples.md` at the top of the repo (#23), edited like a recipe and read when the image is built, instead of a list in the code. Same items as before; matching now also ignores plurals.

## v0.9.3 (2026-10-26)

- The site follows the fleet's front-end conventions (#22). The cook-log form runs on htmx (self-hosted from npm), logging a cook in place without a page reload, and its private POSTs use the fleet's double-submit CSRF token instead of an Origin check. The CSRF cookie is only set on `/me` pages, so visitors still get no cookies.
- Visitors no longer send the cook-log status request: it waits until the sign-in check says you're the owner.
- The service worker is gone (offline isn't needed); the next page load unregisters it and clears its caches.

## v0.9.2 (2026-10-26)

- Request logging and route metrics, the fleet's way (#22): every request gets an id (`X-Request-ID`) and one `request.completed` log line with its route, status, latency and database time, and `/metrics` carries `http_requests_total`, `http_request_duration_seconds` and an in-flight gauge, labelled by route template so every recipe page shares one series. Probes and scrapes are left out of both.

## v0.9.1 (2026-10-25)

- CI checks ingredient units against the house spellings (#21): shorthand like `C`, `tsp.`, `lbs` or `liter` fails with the spelling to use. Nine stragglers fixed, and the Swedish pancakes read in cups.

## v0.9.0 (2026-10-25)

- Recipes can move without breaking anything (#19). A moved recipe lists its old paths under `aliases:`; the old URL redirects, and its cook log, view counts and saved shopping lists follow it. CI fails a move or deletion that leaves no alias.
- The old Dutch baby link (`breakfast/pancakes-german-dutch-baby`, merged away in #2) redirects again.

## v0.8.3 (2026-10-25)

- Hardening (#18): a dough target like `inf` no longer crashes a bread page; the cook log pages show a plain "not right now" page when the database is down instead of an error; the private-page check also verifies who issued the sign-in and ignores email case; the app refuses to start with sign-in turned off when it has prod's full Access config; cook-log dates default to UTC like the counts; CI images are pinned.

## v0.8.2 (2026-10-25)

- `/health` fails (503) when the recipe catalog can't load, so a build with an unreadable recipe never goes live: the old pods keep serving and the pipeline goes red instead of green (#17).

## v0.8.1 (2026-10-25)

- Nearly every recipe now says how much it serves or makes: 155 more, estimated from their quantities and pans.
- Scaling a yield only touches the amount it leads with, so "one 9x13 pan" reads "one 9x13 pan × 2", not "one 18x13 pan". Measured yields scale like ingredients ("about ¾ cups" at ½×).

## v0.8.0 (2026-10-25)

- The site reads recipes straight from their folders and front matter, not from the README. The README's recipe list is now generated from the same data, by CI.
- Recipes can say how much they make: "Serves 6–8" or "Makes 2 loaves" shows under the title and scales with the recipe.
- Tags show as chips on each recipe and open the index filtered to that tag (`/?q=grill`).
- Recipe families come from front matter (`family` and `variant`), so titles read naturally ("Almond bread") while the index still groups them.

## v0.7.2 (2026-10-25)

- The menu opens over the page instead of pushing it down.
- The person dropdown drops its "Dark mode" label and shrinks to fit the switch and the cook log link.

## v0.7.1 (2026-10-25)

- The person button opens a dropdown over the page, like the settings gear in the other fleet apps: a dark-mode switch (🌻 / 🌘) and the cook log link.

## v0.7.0 (2026-10-25)

- A new header: a cart for the shopping list, a menu (all recipes, the shopping list, baker's percentages, and the categories), and a person button for day or night and the cook log.
- The person button shows 👩🏻‍🦳 when the owner's login is current and a plain outline otherwise, so an expired login is visible at a glance.
- Anyone else who reaches `/me` gets a plain "this page is private" page.

## v0.6.0 (2026-10-25)

- Butter reads in sticks, with tablespoons alongside: "¾ stick (6 tablespoons) butter". Scaling keeps both in step, shows cups from two sticks up, and drops to tablespoons when the amount isn't a quarter stick. Cinnamon sticks are still just counted.

## v0.5.0 (2026-10-25)

- Tapping a step marks your place: it finishes every step before it and reopens every step after it. Recipes with separate parts (dough and filling, cake and icing) track each part on its own.
- The header and footer stripes change on every page, with no color repeated on a page.
- The index groups recipe families: "Pancakes" shows once over Classic, Whole Wheat and the rest, and a section no longer repeats its own name ("Bread — Almond" under Bread is just "Almond").

## v0.4.1 (2026-10-25)

- The stripes beside the wordmark link home, like the wordmark.
- Dropped the "lives as Markdown" footer note and the "View or edit the Markdown" link.

## v0.4.0 (2026-10-25)

- The owner's private cook log: "Made it" (with an optional note) at the end of any recipe, "made N times, last on…" or "untested" on each recipe, and a `/me` page with the log, the untested recipes, and the most viewed and most scaled. All of it sits behind Cloudflare Access and never shows to visitors.

## v0.3.0 (2026-10-25)

- Shopping list: "Add to shopping list" on any recipe (at its current scale), then `/list` merges every recipe you're making into one list grouped by store section, with staples collapsed at the bottom. Checking items off there is separate from cook mode. Your list lives only in your browser.
- Pages you've opened keep working without signal, through a small service worker.

## v0.2.0 (2026-10-25)

- Bread recipes show baker's percentages: each ingredient as a share of the flour, the hydration, salt, yeast, sugar and fat ratios with what each one means, and a "make a dough weighing" scaler.
- A theory page at `/learn/bakers-percentages`.
- Gram notes like `(≈240 g)` scale along with the amount.

## v0.1.0 (2026-10-25)

- The public site: every recipe from the README, searchable, with scaling (½× to 3×) and cook mode (check off ingredients and steps; finished items collapse; the current step is highlighted; the screen stays awake).
- Ingredient lines are parsed into amount, unit and item when the image is built. Lines the parser can't read stay as written.
- Aggregate, cookie-free daily view and scale counts in Postgres.
