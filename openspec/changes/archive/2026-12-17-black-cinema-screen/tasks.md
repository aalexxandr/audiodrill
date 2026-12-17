# Tasks

## 1. Black screen band

- [x] 1.1 Add the band rules from design.md decisions 2–4 to the `#col-splitter` block of `task.html` (Edit tool, CRLF kept); verify on a video task with `video-size=max` at 1920×950 that both sides are black, the page has no horizontal scroll, and an audio `?m=` link has no black area
- [x] 1.2 Update the column divider row in `docs/DESIGN.md` (black band instead of "no black area behind it"); verify the row matches the spec delta
- [x] 1.3 Update the full-width bullet of TP-SET-19 in `docs/TASK_PAGE_TESTS.md` to the new expected result; verify it lists the black sides, the normal page below and no band for audio

## 2. Verification

- [x] 2.1 Run impeccable `polish` on the full-width layout and `impeccable detect --changed`; verify no new finding comes from this change
- [x] 2.2 Run the `style-reviewer` agent on the diff and fix blocking findings
- [x] 2.3 Run the `qa-tester` agent at the **behaviour** level on TP-SET-19, TP-LOAD-06 and TP-SET-16 (⋮ menu over the video), with the windows and checks listed in design.md "QA should check"; fix blocking bugs and repeat until PASS
