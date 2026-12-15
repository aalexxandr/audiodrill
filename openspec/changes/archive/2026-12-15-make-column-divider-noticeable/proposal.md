# Proposal

## Why

The customer suggested a way to drag and change the width of the player and text columns: a notch at the top between the two parts, or a vertical handle on the left border of the right column. The Task page already has this feature. `#col-splitter` shipped on 2026-12-10 (commit `b42c260`, archived as `resizable-task-columns`) and is live on `main`. It is a vertical handle between the columns, with drag, keyboard, double-click reset and a remembered width.

The customer did not find it. The handle is a 4×40px bar in the pale border color inside a transparent 16px gutter, so it reads as decoration, not as a control. The problem to solve is discoverability, not a missing feature.

## What Changes

- Make the existing handle look like a handle, quietly: a small pill (8×44px, no fill) with three dots, in the muted gap-border color at rest and teal only on hover and focus, instead of a thin pale bar. The first build (10×56px, tinted, teal dots) was too loud and is reduced.
- Show a thin 1px line along the gutter on hover and keyboard focus, not only while dragging, so the edge between the cards reads as draggable. It is not at full strength, and it runs behind the handle, not through it. This matches the customer's "handle on the left border of the right column" idea.
- Play a one-time hint: the first time a learner sees the divider, the handle nudges sideways twice. It never plays again once the learner has dragged the divider or has seen the hint. It does not play with reduced motion.
- **Bring back the wrap.** When the text column would get narrower than 360px, it moves under the player instead of the player stopping. Dragging the divider (or pressing Right at the widest width) past the two-column limit switches to the full-width player layout the page already has, and the text column goes below it. Dragging the divider back left brings the two columns back. This wrap worked with the old Larger button and was lost when the divider replaced the buttons, because the divider stops at the 360px limit and never reaches the full-width layout.
- - **Redo the full-width ("cinema") layout** (a first build with a black band behind the video was reworked on the owner's review) that the wrap leads to, and that `?m=` and `video-size=max` also show. It keeps its place and behavior, but looks better: no black area at all: the video fits fully inside the window (before, its right part was cut off by the window edge because the player card was capped at 90vw while the video was not), and the page around and below it keeps its normal colors; the divider is a small handle on the video's right edge with a small grab area, not a full-height strip along it. On a touch screen the handle stays visible; with a mouse it shows when the pointer is over the video.
- Other behavior, the limits for the left side, the stored `splitWidth` and the double-click reset do not change.

## Out of scope

- A second control at the top of the page (the "v" notch). Rejected in design.md: two handles for one action, and a top notch scrolls out of view.
- Changing the 240 / 360px limits, the `splitWidth` key, the keyboard steps other than the new Right-at-the-limit step, or phones (700px and less, no divider).
- A new mode for the wrapped state: it is the existing full-width layout (`video-full`, as with `?m=`), restyled, not a new one. No automatic wrap on window resize: the player column shrinks first, as today.
- A narrower black band, a rounded or framed video, or moving the settings panel into the band (rejected in design.md).
- A tutorial, a toast or a tooltip bubble.
- New hotkeys, a button to collapse a column, and the Words page or embed page.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `ui-settings`: dragging past the two-column limit wraps the text column below the player; the limit requirement is amended and a new requirement describes the wrap, with its keyboard path.
- `task-page-appearance`: the "Visible column divider" requirement gains a stronger idle look, a full-height line on hover and focus, and a one-time hint.

## Impact

- `task.html` only: the `#col-splitter` CSS block (~line 1436), `setLeftColWidth` (~line 3860, where the full-width layout sets a black page background inline), and in `tstore.colSplit` a small function for the hint plus the drag and key handlers for the wrap. No `parts/*.js` and no `parts/shared.css` change, so no other page is affected.
- New localStorage key `splitHintSeen`, written once. It is not a preference, so it has no settings control. `docs/ARCHITECTURE.md` lists it next to `splitWidth`.
- `docs/DESIGN.md`: the "Column divider" row is reworded for the new look.
- `docs/TASK_PAGE_TESTS.md`: cases whose expected result changes on purpose: **TP-RESP-03** (the handle is described as "a short teal grip"), **TP-SET-13** ("dragging to the right edge stops where the task column is 360 px wide" now wraps), **TP-SET-17** (End and Right at the limit). New case **TP-SET-18** (hint and hover line). New case **TP-SET-19** (wrap and return, and the look of the full-width layout). **TP-SET-13** also gets a note that the hint does not move the divider. Areas to walk: `SET`, `RESP`, `MEDIA`, `EPI`, `PERSIST`.
- `.claude/scripts/task-page-regression.py`: expected to need no change, because `#col-splitter` keeps its id and size. The hint moves only the inner grip.
- Task rendering: `#col-splitter` rules and the full-width layout's page background change, with no class that task content uses. Tasks that open full width (`?m=`, `video-size=max`) change on purpose: the page background below the video is no longer black. The every-task comparison is still run; the expected differences are those full-width tasks only.
- No new dependency or CDN is added.
