# Proposal

## Why

A mobile audit of the Tasks page (emulated phones, 320–844px, touch, 2026-12-10) found that in landscape on a phone up to 700px wide the fixed video fills the screen and hides the task, and that several states scroll sideways or need very precise taps.

## What Changes

Found in the audit, in order of impact:

| # | Problem | Measured |
|---|---|---|
| M1 | Landscape phone (667×375): the fixed video covers the text, the gap being typed into and the settings | video 300px of 375px |
| M2 | `tasklist/shadowing.txt`: a long link makes the whole page scroll sideways (known issue Q14) | page 656px on a 375px screen |
| M3 | A long answer typed into a gap pushes the page sideways and the gap off screen (Q20) | page 640px on 375px |
| M4 | 320px phones: sideways scroll from the episode navigation after the task, and from the address field on the start page | page 326px / 324px |
| M5 | The open line reader makes the page wider than the screen (Q9) | 378px on 375px |
| M6 | The language, voice and "Translate to" lists have text under 16px, so iPhone Safari zooms the page when one is tapped | 15.2px |
| M7 | Small tap areas in the settings: voice test, section chevrons, "Advanced settings" | 18×18, 20×17, 18px high |

All seven are fixed with CSS and small markup or script changes. The look of the page does not change: only a shorter video in landscape, wrapped long text, and larger invisible tap areas.

TP cases whose expected result changes on purpose: **TP-RESP-01** (no 378px exception; also 320px), **TP-RESP-04** (settings tap areas). New: **TP-RESP-06** (landscape phone), **TP-RESP-07** (long content).

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `ui-settings`: the phone layout requirement now covers 320px, landscape and long content; adds touch requirements for the Tasks page.

## Impact

- `task.html` only (styles, possibly a line of markup). No `parts/*.js` file or `parts/shared.css` is changed, so no other page is affected.
- `docs/TASK_PAGE_TESTS.md`, `docs/KNOWN_ISSUES.md` (Q9, Q14, Q20 resolved).
- Task content styling changes (wrapping, gap width), so every task in the content snapshot is compared.
- No new dependency or CDN.

## Out of scope

- Other pages (Words & phrases, games, home, info): the owner chose the Tasks page only.
- Visual redesign of the phone layout.
- The Google Translate widget in the footer (third party).
- The tip arrow that points off screen on phones (Q15): it lives in the shared `parts/audiodrill-task.js`.
- What emulation cannot test: microphone and speech recognition, the on-screen keyboard, real Safari. These are listed for a manual check.
