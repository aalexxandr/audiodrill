# Design

## Context

See proposal.md for the findings. Everything involved is in `task.html`:

- Phone styles are in `@media screen and (max-width: 700px)` (line ~679). `#player-box-bgr` is `position: fixed`, and `.yt-video, #html-video` are `height: 45vw`. The space under it is reserved by `#settings-spacer` (`45vw` when there is no audio player, otherwise 80px).
- `#rightColumn` is a flex item with `min-width: auto`, so anything in a task that cannot wrap widens the whole page. This is the cause of M2, M3 and M4.
- Gap width is set inline by `adjustGapWidth` (line ~1771) from the typed text, with no upper bound.
- `#episode-nav` (after the task) needs 326px; the narrow-column rules added for `#episode-nav-side` do not apply to it.
- The start page address field `#media-url` has `style="width: stretch"`.

## Goals / Non-Goals

**Goals:** fix each finding with the smallest CSS rule that removes its cause.

**Non-Goals:** reworking the fixed-player layout; changing desktop behavior.

## Decisions

1. **Landscape: shrink the video, keep it fixed.** Under `(max-width: 700px) and (max-height: 500px)`, video height is `min(45vw, 40vh)`, and the `#settings-spacer` rule uses the same value.
   *Rejected:* letting the video scroll away (the learner could no longer watch while reading). *Rejected:* a two-column landscape layout (a redesign).

2. **Wrap inside the task, don't clip the page.** `overflow-wrap: anywhere` on the task text (not its tables), which also lowers its min-content width. Found while implementing: at ≤700px `#page-row` is a wrapping column, so `#rightColumn` grows to its widest content; it also needs `max-width: 100%`.
   *Rejected:* `overflow-x: hidden` on the page, which hides the problem and cuts content off. *Rejected:* `min-width: 0` alone on `#rightColumn`, which lets text spill out of the card.

3. **Cap the gap with CSS** (`max-width: calc(100% - 12px)` on text gaps, leaving room for the border and padding), leaving `adjustGapWidth` unchanged. A longer answer scrolls inside the field, as any text input does.

4. **Episode navigation on phones: less side padding when narrow**, by extending the existing container query to `#episode-nav`. The full labels stay.

5. **Start page field and line reader:** constrain `#media-url` to its container; keep the reader's close button inside the screen edge. The exact rule for the reader is chosen after inspecting `.close-x01` in the reader; verify by `scrollWidth`.

6. **16px lists on phones only**, so desktop keeps its compact panel.
   *Rejected:* `maximum-scale=1` in the viewport tag, which would stop people from zooming.

7. **Bigger tap areas with a transparent pseudo-element**, the pattern `#topMenuBtn::before` already uses (line ~1354). Nothing moves. Areas must not overlap a neighboring control.

## UI/UX

Mode: Operate. Refinement of `docs/DESIGN.md`, whose 32px touch target is the size used here. Source: impeccable `audit` run on the Tasks page.

| Item | Where | States and notes |
|---|---|---|
| Landscape video | phone media block | letterboxed by the player itself; audio tasks unchanged |
| Wrapping | task text | day and night identical |
| Gap cap | text gaps | focus, correct and wrong colors unchanged |
| Lists at 16px | settings panel | rows may grow by a pixel or two; labels must not wrap differently at 320px |
| Tap areas | settings panel | invisible; focus outline stays on the visible control |

No new colors, copy, or motion. Accessibility: zoom stays enabled.

**QA should look at:** 667×375 and 568×320 landscape with a YouTube task, an audio task and the settings open; 375×667 unchanged compared with HEAD; 320px; night mode; desktop unchanged.

## Risks / Trade-offs

- A 150px-high video is small → it is still watchable, and the player's full-screen button remains.
- `overflow-wrap: anywhere` could change how tables or narrow columns in some task wrap → every snapshot task is compared on desktop and checked for sideways scroll on a phone.
- An enlarged tap area could steal taps from a neighbor → check each by hit testing.
- Emulation is not a real phone → manual check list in the follow-up.
