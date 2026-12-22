# Status — ui-style-control-room

- **Base branch**: main
- **Session branch**: `forge/ui-style-control-room`

## Log

<!-- One line per event, newest last. Examples:
started: 2026-01-01T10:00:00Z, mode: A, base: main
T1 done: <commit-sha> (reviewed: approved)
B1 merged into forge/ui-style-control-room
T3 done: ba00eab (reviewed: approved; on the session branch, B2 sequential)
T4 done: 5905b11 (reviewed: approved; served via nginx, all assets return their own type and size)
T5 done: 3f52c01 (reviewed: approved)
B3 merged into forge/ui-style-control-room
checks: backend pytest 2 passed, ruff check ok, ruff format --check ok (run with a throwaway POSTGRES_PASSWORD; no .env present)
diff cross-reference: every changed file is declared by a task, except CLAUDE.md, which is the separate pre-execution commit 99b252a the user asked for (not a task scope leak)
-->

started: 2026-12-22T11:00:05Z, mode: A, base: main
T1 done: c763b7f (reviewed: approved)
T2 paused: JetBrains Mono 2.304 ships no variable woff2 (only a variable TTF and static woff2 files). User decision 2026-12-22: convert the upstream variable TTF to woff2 with fontTools; Files unchanged.
T2 done: 18a76d0 (reviewed: approved; JetBrains Mono woff2 converted locally from the upstream variable TTF)
B1 merged into forge/ui-style-control-room

## Manual checks

<!-- Copied from plan.md, extended by the reviewer. The user ticks them off before the PR. -->

- [ ] T1 – http://localhost:8080, DevTools Computed on `:root` – the token values resolve as in research.md; `/css/tokens.css` is served as `text/css`, not the HTML fallback.
- [ ] T1 – http://localhost:8080 – the muted text and the label on the stop button are easy to read (5.6:1 and 5.7:1).
- [ ] T2 – DevTools Network, reload – `fonts.css`, `tokens.css`, `base.css` return `text/css`; both `.woff2` return `font/woff2` at about 352 KB (Inter) and 113 KB (JetBrains Mono), not the size of `index.html`.
- [ ] T2 – DevTools Computed/Fonts pane on body text and on a mono element – the rendered fonts are Inter and JetBrains Mono, not the fallbacks.
- [ ] T2 – DevTools Network Offline (or Wi-Fi off), hard reload – same fonts; no request to another origin.
- [ ] T3 – Tab through the page – every link and button shows a visible 2px accent focus ring.
- [ ] T3 – DevTools Rendering, deuteranopia emulation – the ok and unreachable states still differ by their text labels.
- [ ] T3 – DevTools Rendering, prefers-reduced-motion: reduce – no button transition.
- [ ] T3 – Compare against the Control Room board – muted text on the card, primary and danger buttons look as designed.
- [ ] T4 – http://localhost:8080 with the backend running – green dot, label "ok" and "(v…)" with the version in JetBrains Mono.
- [ ] T4 – `docker compose stop backend`, reload – red dot with the label "unreachable" (briefly grey "checking…" first); start the backend again afterwards.
- [ ] T4 – Narrow window (about 360 px) – the card and the key-value rows don't overflow.

## Drive-by observations

<!-- Things implementers noticed but deliberately did not change -->

- `base.css` `.btn:hover` uses `filter: brightness(1.1)`; on the transparent `.btn-quiet` the hover feedback is weak (T3 reviewer).
- `base.css` uses literal sizes for the status dot (10px) and the 44px touch target; a local custom property would be tidier (T3 reviewer).

## Completion

<!-- Written after all batches succeed: tasks completed, files touched, total commits, PR link -->
