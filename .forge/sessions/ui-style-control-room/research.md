# Research — ui-style-control-room

> What exists. What it constrains. What the change has to respect.

## Chosen direction

Option A from `brainstorm.md`: static design tokens (CSS custom properties) plus a base stylesheet in `web/public/`. There is no build
step, the fonts are self-hosted because the UI must work offline, and every state always carries a text label or icon next to its colour.

## Code map

### Web UI (the only area the change touches)

- `web/public/index.html` — the whole UI today: 18 lines of plain HTML. It has an `<h1>`, a backend status line
  (`<span id="status">checking…</span>`), a link to `/api/docs` and an inline script. The script fetches `/api/health` and writes
  `"<status> (v<version>)"` or `"unreachable"` into the span (`web/public/index.html:8-16`). It has no stylesheet, fonts or other assets.
- `web/nginx.conf` — the only server block. `location /` serves `/usr/share/nginx/html` with `try_files $uri /index.html`
  (`web/nginx.conf:26-29`); `/api/` and `/ws/` are proxied to `backend:8000` (`web/nginx.conf:10-24`). It sets no cache headers, CSP or
  gzip.
- `compose.yaml:7-14` — `web` is a stock `nginx:1.27-alpine` image. `./web/nginx.conf` is mounted as `conf.d/default.conf` and
  `./web/public` as `/usr/share/nginx/html`, both read-only. It has no build or Dockerfile of its own: whatever lies in `web/public/` is
  served as is, and changes show on reload.

### Unaffected but adjacent

- `backend/app/main.py:15-18` — `/api/health`, the only data the placeholder page reads.
- `.gitignore` — ignores `node_modules/` and `web/dist/`, a leftover of a planned build step. It has no rule that would ignore files under
  `web/public/` (fonts, CSS).
- No `.gitattributes`. Git autodetects `.woff2` as binary.

### Design reference (outside the repo)

- The Control Room board on the design canvas (see `brainstorm.md` → Context) holds the palette, the type pairing and a mock of the hub
  screen: robot card, health card, map panel with attribution, mission panel with the cancel button. Exact values from that board:
  - **Colours:** ground `#0E1116`, outer background `#0B0E13`, surface `#161B22`, line `#2A313C`, text `#E6EDF3`, muted `#8B949E`,
    accent `#3DD6D0`, text on the accent `#0B0E13`, OK `#3FB950`, warn `#F5A524`, stop `#F2555A`, text on stop `#0B0E13`.
  - **Map colours:** free `#11161D`, occupied `#3A4350`, zone fill: the accent at 10 % opacity, with a dashed outline at 45 %.
  - **Shape and type:** radius 8 px; labels 11 px, weight 600, uppercase with 0.08 em letter spacing; body 13–16 px; the mission state
    at 18 px; headings 36 px, weight 700.
  - **Weights the mock uses:** Inter 400/500/600/700, JetBrains Mono 400/500.
  - **Contrast, measured:** muted on surface 5.6:1, accent on ground 10.6:1, label on the stop button 5.7:1.

## Contracts to respect

**Health endpoint read by the page** (`backend/app/main.py:15-18`, pinned by `backend/tests/test_health.py:7-10`):

```text
@app.get("/api/health")  ->  {"status": "ok", "version": API_VERSION}
```

**nginx routing** (`web/nginx.conf`): only `/api/` and `/ws/` reach the backend. Every other path is a static file, and a missing one
falls back to `index.html` with status 200. A mistyped stylesheet or font path therefore does not show up as a 404 in the network tab: the
browser gets HTML and drops it (CSS: wrong MIME type; font: decode error).

**MIME types:** checked in the `nginx:1.27-alpine` image. `/etc/nginx/mime.types` maps `text/css css`, `font/woff2 woff2`,
`font/woff woff` and `image/svg+xml svg`, and `/etc/nginx/nginx.conf:15` includes that file before `conf.d/*.conf`. No extra
`types` block is needed for `.css` or `.woff2`.

**Project rules that apply to UI styles** (`CLAUDE.md` → Architecture rules, `README.md` → Safety and Map data):

- "Keep the attribution from the map manifest visible wherever a map is shown". README: "© OpenStreetMap contributors".
- "The UI's stop button is a mission cancel, not a hardware emergency stop", and README says "the UI says so".
- "Robot tokens stay in the backend. The browser only talks to the hub". Self-hosted fonts keep the page free of third-party requests.
- "every … UI state is keyed by `robot_id`". This does not constrain styles directly; there are no robot-specific style hooks today.

**Session decision** (`brainstorm.md` → Decision): every state always shows a label or icon next to its colour, never colour alone.

## Tests at risk

- `backend/tests/test_health.py` — covers `/api/health` and `/api/docs`. Not affected: the change touches no backend file.
- No tests exist for `web/`. No linter or formatter is configured for HTML or CSS, and there is no CI (`.github/` does not exist; CI is
  "planned" in `AGENTS.md`).
- The look can only be checked by a human in the browser. House rule 5 (`AGENTS.md`) puts that check under `## Manual checks` in
  `status.md`. Things a person can check: the fonts load with no network (DevTools offline, or the laptop off Wi-Fi), there are no requests
  to other origins, and the status line renders in the new style for both "ok" and "unreachable".

## External constraints

- **Font sources and licences:**
  - **Inter:** the latest release is 4.1 (November 2024, [rsms/inter releases](https://github.com/rsms/inter/releases),
    [rsms.me/inter/download](https://rsms.me/inter/download)). The release zip contains a variable font (CSS family name `InterVariable`)
    and static fonts.
  - **JetBrains Mono:** the latest release found is 2.304 ([JetBrains/JetBrainsMono releases](https://github.com/JetBrains/JetBrainsMono/releases)).
    Its release zip includes `fonts/webfonts/*.woff2`.
  - **Licence:** both are under the SIL Open Font License 1.1, which allows redistribution with the software as long as the licence text
    goes with the font files.
  - Exact file names and the newest tags should be re-checked against the release pages when the fonts are fetched.
- **Network:** fetching the fonts needs internet once, at implementation time. After that the fonts are in the repo and served by nginx, so
  the running hub needs no internet.
- **Browser support:** CSS custom properties, `@font-face` with `woff2` and variable fonts are supported by every current desktop
  browser. The operator uses a laptop browser; there is no stated support matrix.
- **Size:** there is no performance budget. Pages are served on localhost or the LAN. A variable Inter woff2 is roughly a few hundred
  KB, a static subset of four weights is similar, and JetBrains Mono's two weights are small.

## Open questions

1. **Variable or static font files?** Variable fonts mean one file per family and any weight. Static files mean exactly the weights the mock
   uses (Inter 400/500/600/700, JetBrains Mono 400/500). Both are fine offline. Which do you prefer, or should the plan decide?
2. **Binary fonts in Git.** Committing the woff2 files adds well under 1 MB of binary data to the repo. Is that acceptable, rather than
   for example fetching the fonts in a `web` image build step, which Option A avoided?

**Answers (2026-12-22):**

1. Variable fonts: one woff2 file per family (Inter and JetBrains Mono).
2. Committing the woff2 files to Git is fine. No download step in an image build.

## Drive-by observations

- `.gitignore` still lists `web/dist/` and `node_modules/`, although nothing builds the UI today. That's harmless and fits a later
  framework session.
- `web/nginx.conf` sets no cache headers for static assets. This doesn't matter on localhost; it may matter once the UI grows.
- The `try_files … /index.html` fallback, which hides missing asset paths, is meant for a future single-page app's client-side routing.
  It could later be limited to non-asset paths.
