# Tasks

## 1. Preparation

- [x] 1.1 Run impeccable `shape` and `emil-design-eng` and record changes in design.md `## UI/UX`.

## 2. Button and menu

- [x] 2.1 Restyle `#topMenuBtn`; verify idle, hover, focus, day, night, 375px tap area and full-width video.
- [x] 2.2 Restyle the menu; verify day, night, 375px, a short screen, and closing by ×, Escape and outside click.
- [x] 2.3 Group the items; verify order, Tab order, and that Help, Play lines and Settings still work.

## 3. Settings sheet

- [x] 3.1 Theme `#top-controls`; verify opening from the menu, Ctrl+`,`, "More settings" and the vocabulary button, day, night and 375px.
- [x] 3.2 Verify that controls moved into the sheet and back still work.

## 4. Docs and verification

- [x] 4.1 Update `docs/DESIGN.md`, TP-MENU-01 and new appearance cases in `docs/TASK_PAGE_TESTS.md`; remove Q18 from `docs/KNOWN_ISSUES.md`.
- [x] 4.2 Run impeccable `polish` and `impeccable detect --changed`.
- [x] 4.3 Run `style-reviewer` and fix blocking findings.
- [x] 4.4 Run `qa-tester` on these changes only (owner: no full runs; areas MENU, SET, and the changed items of THEME, RESP, VISUAL; confirm `words/` looks unchanged) until PASS.
