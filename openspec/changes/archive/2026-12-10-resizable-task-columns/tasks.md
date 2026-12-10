# Tasks

## 1. Divider and dragging (task.html)

- [x] 1.1 Add `#col-splitter` to `#page-row` with its ARIA attributes and copy, and its CSS (gutter, sticky grip, states, hidden with a hidden column and at ≤700px, touch hit area, reduced motion, hidden in print), per design.md UI/UX. Verify: visible between the cards at 1280px day and night; absent at 375px and on a task without media.
- [x] 1.2 Add `tstore.colSplit` (limits, apply through `setLeftColWidth`) and the pointer drag with capture, `body.col-resizing`, and the `split-set` class that lifts the text column cap. Verify: the divider stays under the pointer, stops at 240px / 360px and the 85% height limit, works over a YouTube video, and selects no text.
- [x] 1.3 Position the divider at the video's right edge in the full-width layout. Verify: with a `?m=` link, dragging left restores two columns and removes the black background.

## 2. Remembering, keyboard and window resize (task.html)

- [x] 2.1 Save `splitWidth` after a drag; in `setVideoSize` apply the limits and the saved width with the priority from the spec; double-click resets. Verify each scenario of "Column width is remembered", and that `video-size=-1` still hides the column.
- [x] 2.2 Add the keyboard handler (arrows, Shift, Home, End, Enter). Verify the widths change by the specified steps, the page does not scroll, and the line reader does not move on Shift+arrows.
- [x] 2.3 Re-apply the width on window resize. Verify the "Window gets smaller" scenario.

## 3. Remove the size buttons (task.html)

- [x] 3.1 Remove `#video-resize`, its CSS, `initVideoResizer`, `videoResizerReset`, `showVideoResizer` and their calls, `vctrl`, and the related listeners; leave the owner's unrelated commented-out code. Verify: searching `task.html` finds no live reference to them, and video, audio, YouTube and in-task media tasks load with no console errors.

## 4. Docs and test catalog

- [x] 4.1 In `docs/TASK_PAGE_TESTS.md`, rewrite TP-SET-13 (no size buttons; drag and limits) and TP-PERSIST-04 (dragged width survives reload), update TP-MEDIA-12 and TP-RESP-03, add TP-SET-16 (reset and priority) and TP-SET-17 (keyboard), and update the Inventory rows. Verify every case matches the spec scenarios.
- [x] 4.2 In `.claude/scripts/task-page-regression.py`, rewrite `TP-SET-13` for the divider and add its selector to `SEL`. Verify the case passes on the working tree.
- [x] 4.3 Update `docs/DESIGN.md` (replace the "Video size" component row with the divider; Layout section) and `docs/ARCHITECTURE.md` (the `splitWidth` key, the section map). Verify no doc still describes the buttons.

## 5. Review and QA

- [ ] 5.1 Run `review-animations` on the divider and impeccable `polish`; apply findings within this change's scope.
- [x] 5.2 Run the `style-reviewer` agent on the diff and fix blocking findings.
- [x] 5.3 Make sure `_content/` exists, then run the `qa-tester` agent until PASS. Tell it: this is a Task page change and a task rendering change (expected differences: `#video-resize` is gone, `#col-splitter` is added, task content is unchanged, and any width outside the new limits is clamped); run `compare-task-renders.py` and the catalog pre-check; walk the areas LOAD, URL, MEDIA, STREAM, SET, PERSIST, KEY, RESP, HEALTH, VISUAL; changed cases TP-SET-13, TP-PERSIST-04, TP-MEDIA-12, TP-RESP-03, new TP-SET-16 and TP-SET-17; test desktop, mobile and touch, day and night, console, and `impeccable detect --changed`. Verify: qa-tester returns PASS.

## 6. Episode navigation in a narrow player column

- [x] 6.1 In `task.html`, show "N / M" and "All" in `#episode-nav-side` when it is too narrow for the full labels (container query, per design.md decision 9), keeping "All episodes" as the link's accessible name. Verify: on `eaw02` at 240px and every width up to 400px nothing sticks out of the player card; from about 300px the full labels are back; `#episode-nav` on a phone is unchanged; a three-digit counter also fits at 240px.
- [x] 6.2 Add the narrow-column check to TP-EPI-05 in `docs/TASK_PAGE_TESTS.md`. Verify it matches the spec scenarios.
- [x] 6.3 Run `style-reviewer`, then `qa-tester` for this fix only: areas EPI, SET (divider) and RESP, widths 240, 300 and 400px, day and night, phone, console, and the catalog pre-check. Verify: qa-tester returns PASS.
