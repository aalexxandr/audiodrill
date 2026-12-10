# Proposal

## Why

On the Task page the learner changes the size of the player and text columns with three buttons (Smaller, Half, Larger) that jump in fixed steps. The learner cannot pick the size they want. A draggable divider between the two columns works like resizing panes in a desktop app: any width, directly, within sensible limits.

## What Changes

- Add a divider with a visible grip between the player column and the task column. Dragging it changes both widths continuously.
- **BREAKING** (UI): remove the Smaller / Half / Larger buttons under the video.
- Limit the widths: the player column is at least 240px, the task column at least 360px, and a video never grows taller than 85% of the window.
- Remember the width the learner chose and use it on later tasks. Double-clicking the divider forgets it and returns to the task's own size.
- Make the divider work from the keyboard (arrows, Home, End, Enter) and with touch on screens wider than 700px.
- With a player column, the task column fills the rest of the page: its 900px cap no longer applies, so on screens wider than about 1330px the two columns are no longer centred.
- The divider also works for audio tasks, where there were no size buttons before.
- In a narrow player column the episode navigation under the video uses short labels ("2 / 34", "All") so that it stays inside the column. **TP-EPI-05** gains this check.

## Out of scope

- Phones (700px and less): columns stay stacked, no divider.
- Resizing heights, or resizing the settings panel or other cards separately.
- Collapsing or hiding a column by dragging.
- The Words page, the embed page and media placed inside the task text.
- The `video-size` option: its syntax and values stay valid.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `ui-settings`: add column resizing with a divider, size limits and a remembered width; change how `video-size` interacts with them; remove the "half" video control.
- `task-page-appearance`: replace the visible video size buttons with a visible column divider.

## Impact

- `task.html`: layout CSS, markup of `#page-row`, the video sizing code. No shared `parts/*.js` file and no `parts/shared.css` changes.
- New localStorage key `splitWidth`.
- `docs/TASK_PAGE_TESTS.md`: cases whose expected result changes on purpose: **TP-SET-13**, **TP-PERSIST-04**, **TP-MEDIA-12** (last sentence about the resizer), **TP-RESP-03**; new cases TP-SET-16 and TP-SET-17; Inventory rows for the player and generated controls.
- `.claude/scripts/task-page-regression.py`: TP-SET-13 and the selector map.
- `docs/DESIGN.md`, `docs/ARCHITECTURE.md`: describe the divider and the new key.
- Task rendering: the change removes CSS from the `task.html` style block and changes column layout, so every snapshot task is compared. Task content should render the same.
- No new dependency or CDN.
