# Brainstorm — ui-style-control-room

> Divergent options. No commitments. No code.

## Topic

Make "Control Room" the visual foundation of the hub's web UI. It is a dark operations-console style in which colour is used only for
state and for the robot's path. The question is how to bring its palette, type and base components into `web/` so that every later UI
session (robot card, map library, mission panel) builds on it, without deciding more than we need to today.

## Context

- The UI is a placeholder: [web/public/index.html](../../../web/public/index.html) is plain HTML. nginx serves `web/public/` read-only
  and proxies `/api` and `/ws` ([web/nginx.conf](../../../web/nginx.conf)). There is no build step and no frontend framework yet.
- Four style directions were explored on a design canvas ([Hub UI style directions](https://claude.ai/artifact/HkiaCx43cQm5SUuU6sL9db), private to the owner).
  Control Room was picked.
- Control Room palette: ground `#0E1116`, surface `#161B22`, line `#2A313C`, text `#E6EDF3`, muted `#8B949E`, accent (cyan) `#3DD6D0`,
  OK `#3FB950`, warn `#F5A524`, stop `#F2555A`. Fonts: Inter for UI text, JetBrains Mono for numbers, ids and coordinates. Contrast was
  checked: muted text on a surface is 5.6:1, the accent on the ground 10.6:1, the label on the stop button 5.7:1.
- Rules from `CLAUDE.md` that the style must carry: the ODbL attribution is visible wherever a map is shown; the stop button is a
  mission cancel and must not look or read like a hardware emergency stop; the UI is keyed by `robot_id`, never a global "current robot".
- The hub runs on the operator's laptop on the local network, possibly with no internet access in the field.

## Options

### Option A: Static design tokens and a base stylesheet, no build step

**Approach.** Add a token stylesheet to `web/public/` that defines the palette, type scale, spacing, radii and status colours as CSS
custom properties. Next to it goes a small base stylesheet with the page ground, typography, buttons (primary, quiet, danger), cards,
status dots, key-value rows and the map attribution line. Self-host the two fonts as woff2 files. Restyle the placeholder page with them
as proof. Whatever framework is chosen later reads the same variables.

**Requires.** Two CSS files, font files (both families are under the SIL Open Font License, so their licence files ship with them), an
updated placeholder page. No new dependencies, no change to compose or nginx, no contract changes.

**Costs.** Small: about a day. There's little risk because nothing builds. The trade-off is that the components are only CSS classes,
so they would be wrapped again as framework components later. That's cheap, but it is a second step.

**Enables.** The style is fixed before the framework decision and doesn't depend on it. Tokens can be reused in the map renderer later
(read from the CSS variables). The UI works offline.

**Indicator.** ✅

---

### Option B: Choose the frontend stack now and build the theme inside it

**Approach.** Combine the style with the frontend decision: add a Vite + TypeScript app (React or Svelte) with a build container whose
output nginx serves. The theme lives in that app as CSS variables plus typed components (`StatusDot`, `Card`, `CancelMissionButton`,
`MapAttribution`).

**Requires.** A chosen framework, `package.json` and a lockfile, a Node build stage (multi-stage image for `web`, or a bind-mounted
`dist/`), changes to `compose.yaml` and the `web` service, CI for lint and tests of the frontend.

**Costs.** Several days. It also makes the framework decision inside a session about style, so that decision gets less attention than it
deserves. More moving parts in the compose stack, and dependency updates to maintain from then on.

**Enables.** Real components from the start. Later UI sessions can start building screens immediately.

**Indicator.** ⚠️ This is the right next step after the style, but as its own session (see Open questions).

---

### Option C: One token source that generates CSS and TypeScript constants

**Approach.** Keep the tokens in one source file (for example the W3C design-tokens JSON format) and generate the CSS variables and a
TS/JSON constants file from it. The map renderer (canvas or WebGL) then gets the occupancy, zone and path colours as numbers, not by
reading the DOM.

**Requires.** A token file, a generator (Style Dictionary or a small script) and a place to run it, so in effect a build step.

**Costs.** Medium. A generator to maintain before there is a second consumer of the tokens: the map renderer doesn't exist yet.

**Enables.** One source of truth for the UI and the map renderer, plus theme variants (for example a light theme for projectors) without
editing CSS by hand.

**Indicator.** ⚠️ Worth it once the map renderer exists. Before that it adds work and buys nothing.

---

### Option D: A component library or Tailwind theme set to the palette

**Approach.** Adopt a ready-made library (for example Tailwind with a custom theme, or a dark-capable component kit) and configure it
with the Control Room colours and fonts, so buttons, dialogs and tables come for free.

**Requires.** A framework (so everything Option B needs) plus the library and its configuration.

**Costs.** Locks in the stack and the library at the same time. Library defaults (shadows, gradients, rounded "SaaS" components) push back
against the sparse console look, and overriding them costs time.

**Enables.** Fast forms and dialogs later, and accessibility handled by the library.

**Indicator.** ❌ for now: it depends on Option B and fights the style. Reconsider inside the framework session.

## Considered and rejected

- **Loading the fonts from the Google Fonts CDN.** Needs internet access the hub may not have in the field, and it sends a request to a
  third party on every load.
- **Shipping all four styles as switchable themes.** Scope creep. One style is chosen; a light variant can come later through tokens.
- **Copying the design canvas's HTML into `web/`.** It is written in the canvas's own component format, not as application code, and
  it holds sample data.

## Recommendation

Option A. It fixes the look in a small, reviewable change, needs no build step or framework, and leaves the framework choice (Option B,
and with it D) to its own session. Choosing the style and choosing the framework are two different decisions. Bundling them would make
the bigger one in passing. Option C becomes worthwhile when the map renderer needs the same colours.

## Open questions

1. Must the UI work with no internet access? (This decides self-hosted fonts. The recommendation assumes yes.)
2. Is a light variant needed soon (projector, bright sunlight outdoors)? If so, name the tokens by role (`--surface`, `--text-muted`)
   rather than by value, which A does anyway, and keep C in view.
3. Status colours: OK green and stop red are close in lightness. Should every state always carry a text label or icon next to the colour?
   The mock does this; making it a rule of the base styles is cheap.
4. Should the frontend framework session (React vs Svelte vs none) follow right after this one, or wait until the robot agent's API
   exists?

## Decision

Chosen: Option A (static design tokens and a base stylesheet, no build step) — 2026-12-22 — The UI must work offline, so the fonts
are self-hosted. Every state always carries a text label or icon next to its colour, never colour alone; this is a rule of the base
styles. Open questions 2 (light variant) and 4 (timing of the framework session) were not answered; they don't block this session.
