# Tasks

## 1. Landscape (M1)

- [x] 1.1 In `task.html`, cap the fixed video and the matching `#settings-spacer` at `min(45vw, 40vh)` under 700px wide and 500px high (design decision 1). Verify: at 667×375 and 568×320 the video is at most 40% of the height, nothing overlaps the settings button or the first task line; at 375×667 sizes equal HEAD; audio tasks look as before.
- [x] 1.2 Add TP-RESP-06 (landscape phone) to `docs/TASK_PAGE_TESTS.md`. Verify it matches the spec scenarios.

## 2. No sideways scroll (M2–M5)

- [x] 2.1 Wrap long links and words in the task text. Verify: `shadowing.txt` has `scrollWidth` equal to the screen at 320 and 375px.
- [x] 2.2 Cap text gaps at the column width. Verify: a 50-character answer at 375px leaves `scrollWidth` at 375 and the gap on screen.
- [x] 2.3 Fit `#episode-nav` and the start page `#media-url` into 320px. Verify: `scrollWidth` is 320 on the start page, `eaw02` and `voa110`, with full episode labels.
- [x] 2.4 Keep the line reader's close button on screen. Verify: `scrollWidth` is 375 with the reader open, and the button closes it.
- [x] 2.5 Update TP-RESP-01, add TP-RESP-07 (long content), and remove Q9, Q14 and Q20 from `docs/KNOWN_ISSUES.md`. Verify no case still expects 378px; update `.claude/scripts/task-page-regression.py` if it does.

## 3. Touch (M6, M7)

- [x] 3.1 Use 16px text in the settings lists at 700px and less. Verify: computed size at least 16px at 375px, rows still aligned at 320px, desktop unchanged.
- [x] 3.2 Give the voice test button, the settings chevrons and "Advanced settings" 32×32px tap areas with a pseudo-element. Verify by hit testing that each reaches 32px and no neighboring control lost its own area.
- [x] 3.3 Update TP-RESP-04. Verify it lists the new sizes.

## 4. Review and QA

- [x] 4.1 Run the `style-reviewer` agent on the diff and fix blocking findings.
- [x] 4.2 Run the `qa-tester` agent until PASS. Tell it: this is a Task page change and a task rendering change (expected difference: long unbroken text and long gaps now wrap or are capped; nothing else changes on desktop); run `compare-task-renders.py`, the catalog pre-check and `impeccable detect --changed`; walk RESP, SET, MEDIA and EPI; test 320, 375, 667×375, 568×320 and desktop, day and night, console; check every snapshot task for sideways scroll at 375px and report any that has it, compared with HEAD. Verify: qa-tester returns PASS.

## Workflow follow-up

- The owner checks on a real phone: landscape video, tapping the settings lists on an iPhone (no zoom), voice input into a gap with the keyboard open.
