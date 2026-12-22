# Plan — ui-style-control-room

> Typed task DAG. Files declared. Batches ordered. No code.

## Summary

Bring the Control Room style into `web/public/` as static assets, with no build step and no change to compose or nginx. The plan adds a
token stylesheet (palette, type, spacing, radius, status and map colours as CSS custom properties named by role), two self-hosted
variable woff2 fonts (Inter, JetBrains Mono) with their OFL licence files and an `@font-face` stylesheet, and a base stylesheet with the
page ground, typography, buttons (primary, quiet, danger), cards, status indicators, key-value rows and the map attribution line. The
placeholder page is restyled with them as proof, and a short README section says where the tokens live and which rules the styles carry.
Every state shows a text label next to its colour; this is built into the status component, not left to each screen.

## Tasks

### T1: Add the Control Room design tokens

- **Status**: pending
- **Category**: implementation
- **Depends on**: none
- **Files**: `web/public/css/tokens.css`
- **Creates directory**: true

Create the token stylesheet with CSS custom properties named by role, not by value (`--surface`, `--text-muted`, `--state-ok`), so a light
variant can be added later by overriding them. Include the palette from research (ground, outer background, surface, line, text, muted,
accent, text-on-accent, OK, warn, stop, text-on-stop), the map colours (free, occupied, zone fill, zone outline), radius 8 px, a spacing
scale, a type scale (label 11 px / 600 / uppercase / 0.08 em tracking, body 13-16 px, mission state 18 px, heading 36 px / 700) and the
two font-family stacks with system fallbacks. The file holds only variables and a comment with the measured contrast ratios; it has no
selectors that style elements. Tests: none possible (see Out of scope); the values are checked in the manual checks.

### T2: Add self-hosted variable fonts, licences and @font-face rules

- **Status**: pending
- **Category**: chore
- **Depends on**: none
- **Files**: `web/public/fonts/InterVariable.woff2`, `web/public/fonts/JetBrainsMono-Variable.woff2`, `web/public/fonts/LICENSE-Inter.txt`, `web/public/fonts/LICENSE-JetBrainsMono.txt`, `web/public/css/fonts.css`
- **Creates directory**: true

Fetch one variable woff2 per family from the official release pages (Inter 4.x, JetBrains Mono 2.x; re-check the latest tags and exact file
names, as research notes) and commit them. Each family ships with its SIL OFL 1.1 text and copyright line, as the licence requires. Write
`fonts.css` with one `@font-face` per family, declaring the weight range (Inter 400-700, JetBrains Mono 400-500 is the mock's range, so
declare the range the file really supports), `font-display: swap`, and the family names the tokens use. Paths must be absolute from the
site root, because nginx answers a wrong asset path with `index.html` and status 200, which would hide a typo. Record the source URL and
version of each font in its licence file header or a comment in `fonts.css`. The fetch needs internet once; nothing is downloaded at
image build or run time.

### T3: Add the base stylesheet

- **Status**: pending
- **Category**: implementation
- **Depends on**: T1
- **Files**: `web/public/css/base.css`

Write the base styles on top of the tokens only (no literal colours; every colour comes from a variable). Cover: page ground and text,
typography including the uppercase label class and a mono class for numbers, ids and coordinates, buttons (primary, quiet, danger) with
visible focus rings, cards, key-value rows, and the map attribution line (small, muted, always legible). The status component is a dot
plus a mandatory text label in one element, with ok, warn, stop and neutral variants, so colour is never the only signal; document this
rule in a comment at the top of the component. The danger button style is for "cancel mission" and must not look like a hardware
emergency stop: no alarm iconography or full-bleed red treatment, and its label carries the word "cancel". This depends on T1 because it
reads the variables; it is independent of T2 as fallbacks cover the fonts.

### T4: Restyle the placeholder page with the new style

- **Status**: pending
- **Category**: implementation
- **Depends on**: T1, T2, T3
- **Files**: `web/public/index.html`

Link `fonts.css`, `tokens.css` and `base.css` (absolute paths, tokens before base) and rebuild the page markup with the base classes: a
heading, a card with a key-value row for the backend status, and the `/api/docs` link in the quiet style. The existing script keeps
reading `/api/health` and keeps its text output (`<status> (v<version>)` or `unreachable`), and in addition sets the status component's
variant: ok for a healthy answer, stop for "unreachable", neutral while checking. The label text stays next to the dot in every state. No
other behaviour changes and no third-party requests are added. The page is the only proof of the style for now, so it should use at least
one card, one status component and the mono class.

### T5: Document the style foundation in the README

- **Status**: pending
- **Category**: docs
- **Depends on**: T3
- **Files**: `README.md`

Add a short "UI style" section: the Control Room direction in one sentence; where the tokens, fonts and base styles live; that colours
are named by role and no stylesheet outside `tokens.css` may hold a literal colour; the labels-always rule for states; the stop button is
a mission cancel and is styled as such; the ODbL attribution line must be shown wherever a map is; the fonts are committed, self-hosted
and under the SIL OFL, with licences next to them, so the UI works offline. Link the design canvas only as a pointer (it is private to
the owner). `CLAUDE.md` is deliberately not edited: it has uncommitted changes outside this session and already holds the architecture
rules the style depends on.

## Execution batches

| Batch | Tasks  | Strategy   | Notes                                                                |
| ----- | ------ | ---------- | -------------------------------------------------------------------- |
| B1    | T1, T2 | parallel   | Disjoint files (tokens vs fonts and fonts.css); both independent     |
| B2    | T3     | sequential | Needs the variable names from T1                                     |
| B3    | T4, T5 | parallel   | Disjoint files (`index.html` vs `README.md`); both need final styles |

## Critical path

T1 → T3 → T4 (3 tasks)

## Manual checks

The look and the asset serving can only be checked in a browser against the running stack (`docker compose up -d`, http://localhost:8080).
There are no web tests and no web linter, and nginx falls back to `index.html` with status 200 for missing assets, so check content types
explicitly.

- [ ] T2 – DevTools Network tab, reload – `fonts.css`, `tokens.css`, `base.css` return `text/css`, and both `.woff2` files return `font/woff2` with their real size (not the size of `index.html`) – a wrong path shows up here only as HTML with status 200.
- [ ] T2 – DevTools Computed/Fonts pane on body text and on a mono element – the rendered fonts are Inter and JetBrains Mono, not the fallbacks.
- [ ] T2 – DevTools Network set to Offline (or laptop off Wi-Fi), hard reload – page renders with the same fonts; the Network tab shows no request to another origin.
- [ ] T1 – Page in the browser – colours match the Control Room board (ground, surface, line, accent, ok, warn, stop); the muted text is readable on the card.
- [ ] T4 – Page with backend running – the status line shows the label text with the green dot, in the mono style for the version.
- [ ] T4 – `docker compose stop backend`, reload – the status line shows "unreachable" with the red dot and the text label next to it, so the two states differ by text as well as colour.
- [ ] T3 – Tab through the page – every link and button shows a visible focus ring.
- [ ] T3 – Browser colour-blindness emulation (DevTools Rendering tab, deuteranopia) – ok and unreachable states are still told apart by their labels.

## Out of scope

- **Automated tests for the CSS.** There is no web test or lint tooling, and adding some (Node, stylelint, Playwright) means a build or
  tooling decision that belongs to the frontend-framework session. A cheap static check without new tooling is not possible, so the
  checks above are manual. The backend suite is unaffected (no backend file changes).
- **Frontend framework (Option B and D), token generation (Option C) and a light theme.** Open questions 2 and 4 stay open; the
  role-based names keep a light variant cheap.
- **Map renderer colours as TypeScript constants.** The map colour tokens are defined, but nothing reads them yet.
- **nginx changes**: cache headers, gzip, a CSP, and limiting the `try_files … /index.html` fallback to non-asset paths. No change to
  `web/nginx.conf` or `compose.yaml`.
- **Components beyond the base set** (dialogs, tables, forms, robot card, map panel, mission panel). They come with the UI sessions that
  need them.
- **`CLAUDE.md` edit**, because of its uncommitted changes (see T5). A follow-up can add a one-line pointer to the README section.
- **Cleanup of `.gitignore` leftovers** (`web/dist/`, `node_modules/`).

## Rollback strategy

Revert the session's commits or PR. The change is additive static files plus one restyled page and a README section; nothing else reads
them, so there is no data or migration to undo. If only the fonts go wrong (for example an unclear licence), the font-family stacks in
the tokens fall back to system fonts, so removing `fonts.css` and the font files leaves a working page.
