# Design

## Context

All of this lives in `task.html`:

- `#page-row` (flex, wraps, centered) holds `#left-column` and `#rightColumn` (`.right-column`: `flex: 1 1`, `max-width: 900px`).
- The player column has no width of its own. `setLeftColWidth(px)` (line ~3818) sets the width of `#player-with-settings` and the YouTube box. When the width reaches `getMaxVideoWidth()` it switches to a full-width black layout (class `no-card`).
- `setVideoSize(cmd)` (line ~3889) is the single entry point: task `video-size`, URL, defaults (400, 280, `max`), hide (`-1`), and the buttons (`smaller`, `half`, `bigger`). It is the only code that un-hides the column. It writes `localStorage.videoWidth`, which nothing reads back.
- The buttons are `#video-resize`, built by `initVideoResizer()`, shown and hidden by `showVideoResizer()` / `videoResizerReset()`, with CSS in three places.
- There is no window `resize` listener.

## Goals / Non-Goals

**Goals:** continuous resizing through the existing `setLeftColWidth`, so video, YouTube and audio sizing keep working; one place that enforces the limits.

**Non-Goals:** rebuilding the layout with CSS grid; fixing how inline widths survive a resize down to phone width (pre-existing).

## Decisions

1. **A real element between the columns**, `#col-splitter`, placed in `#page-row` right after `#left-column`. CSS hides it with `#left-column[hidden] + #col-splitter` and at ≤700px, so no JS has to track visibility. It is also hidden when media sits in the task text, because the column is hidden then.
   *Rejected:* CSS `resize: horizontal` on the left column (a commented-out earlier attempt): the handle is a tiny corner mark, it can't be styled or limited well, and a YouTube iframe covers it.

2. **Pointer events with `setPointerCapture`.** While dragging, `body.col-resizing` sets the resize cursor, `user-select: none` and `pointer-events: none` on iframes, so YouTube cannot swallow the drag. `preventDefault` on `pointerdown` stops text selection. `touch-action: none` on the divider covers tablets. A second pointer is ignored; `pointercancel` and `lostpointercapture` end the drag.

3. **One namespace, `tstore.colSplit`**, owns the limits, the applied width, saving and reset. Limits:
   - `MIN_LEFT` = 240 (the existing `players.minWidth`).
   - `MIN_RIGHT` = 360: the text, gaps and header icons still fit.
   - max left = row width − divider − 360, also below `getMaxVideoWidth()` so a drag never flips into the full-width layout; for video also ≤ 85% of window height × 16/9. Never below 240.

   Applying a width means: clamp, set `players.videoWidth`, call `setLeftColWidth`.

4. **`setVideoSize` stays**, with all its commands, since tasks and URLs use it. Only the button state code (`vctrl`) goes. After computing a width it clamps it (unless the result is full width), and uses the saved `splitWidth` instead when there is one and the URL has no `video-size`. Hide values return early as today.

5. **Persist in a new key, `splitWidth`**, written only when the learner moves the divider (on drag end or key press, not on a click without movement).
   *Rejected:* reusing `videoWidth`. The page writes it on every load, so a task default would look like the learner's choice.

6. **The 900px text cap is lifted whenever the divider is shown beside the player** (CSS only; it also overrides a task's `max-width` x-var). The two columns fill the page, so the divider stays under the pointer and the player changes by exactly the distance dragged. Chosen by the owner during QA.
   *Rejected:* lifting the cap on the first drag (the first build did this; on screens wider than ~1330px the centred pair snapped to the left edge and a 50px drag left made the player 237px wider). *Rejected:* keeping the pair centred at a fixed total width (the columns could never reach the screen edges).

7. **Row does not wrap while the divider is shown** and the right column gets `min-width: 0`, so a wide element in a task cannot push the text column under the player. Full-width mode keeps wrapping; there the divider is positioned over the right edge of the video.

8. **Window resize** re-applies the wanted width (saved or task default) through the clamp, without overwriting the saved value. Skipped at ≤700px and in full-width mode.

9. **Short episode labels in a narrow player column.** The navigation under the video needs about 300px for its full labels, so below that "Previous" and "Next" stick out of the card. A CSS container query on `#episode-nav-side` (`container-type: inline-size`) reacts to the column width, not the window: when the box is too narrow, the counter reads "2 / 34", the link reads "All", and the grid columns become `auto 1fr auto`. Checked in the browser: this fits in one row at 240px. The copy after the task (`#episode-nav`, used on phones) keeps the full labels. Because `getEpisodeNavigation()` is in `parts/audiodrill-task.js`, which other pages load, prefer doing this in `task.html` only; the "All" link keeps an accessible name of "All episodes".
   *Rejected:* raising the player minimum to 300px (the video could not be made as small). *Rejected:* moving the buttons to a second row (taller, and the owner preferred shorter text). *Rejected:* hiding the counter and the link (loses the episode number and the way to the list).

## UI/UX

Mode: Operate. A refinement of `docs/DESIGN.md`. No `PRODUCT.md`; the existing implementation is the authority.

**Where:** `#col-splitter` in `#page-row`, `task.html` ~line 3267. It replaces `#video-resize` (line ~1616).

**Look:** a 16px transparent gutter, full row height, replacing the two 0.5em column margins. In it, a 4×40px rounded grip, sticky at the vertical middle of the window. No permanent full-height line, so the two cards stay the main shapes.

**Reuses:** theme variables `--color-cfe8e4-2a323c` (card border) and `--color-0f766e-2dd4bf` (action, focus), `--color-e3f4f1-12332f` (tint). No new colors. If the idle grip in the border color is too faint to notice, use the gap border pair (`#5aaea4` / `#2f7d73`) already in the theme.

| State | Appearance |
|---|---|
| Default | grip in the border color; cursor `col-resize` |
| Hover (`hover: hover` and `pointer: fine`) | grip in the action color |
| Focus-visible | 2px action-color outline around the grip |
| Dragging | grip in the action color plus a 2px line over the full gutter height; cursor held page-wide |
| At a limit | the divider stops; no bounce or message |
| Disabled, loading, error, empty | none: the divider is hidden whenever the column is |

**Motion:** only the color change, `transition: background-color 120ms ease`. Width follows the pointer with no easing or spring, and keyboard steps are instant. `prefers-reduced-motion: reduce` removes the transition.

**Mobile and night:** hidden at ≤700px. On touch screens above 700px the hit area widens to 32px with a pseudo-element, without moving the layout. Night colors come from the variables.

**Accessibility:** `role="separator"`, `aria-orientation="vertical"`, `tabindex="0"`, `aria-valuenow/min/max` in px. Keys as in the spec; the handler calls `preventDefault` and `stopPropagation` so Shift+arrows don't also move the line reader.

**Copy:** `aria-label="Resize the player and text columns"`, `title="Drag to resize. Double-click to reset."`

**Rejected:** keeping the buttons next to the divider (the request is to remove them); snap points at 25/50/75% (fights "any size"); a grip with arrow icons (more noise than a bar with a resize cursor).

**QA should look at:** grip visibility day and night on both cards; drag over a YouTube video; no text selection during a drag; both limits; full-width `?m=` view; 701px, 1280px, 2560px widths; the settings panel at 240px; touch drag.

## Risks / Trade-offs

- A remembered width overrides a series author's `video-size` → double-click resets; URL `video-size` still wins.
- Wide task content (tables, images) may overflow a 360px column instead of wrapping below → covered by the every-task comparison and a check at the limit.
- On very wide screens text lines are long → the learner can widen the player to shorten them.
- Removing `showVideoResizer` touches several call sites → search for every name after editing, and check the console.

## Migration Plan

Static deploy. Rollback is a revert; a leftover `splitWidth` key is ignored by the old code.
