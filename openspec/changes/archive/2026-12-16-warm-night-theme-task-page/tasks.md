# Tasks

## 1. Night palette

- [x] 1.1 In the `task.html` style block, set the night values of design D1 and rename the changed variables and their uses (D2). Verify: a search finds no old variable name or old night hex in `task.html`, and the day values are unchanged.
- [x] 1.2 Set the shared variables and night body color for the Task page (D3) and the phone menu backing (D4). Verify in night mode: footer links, speed and pause labels and tooltips are readable and nothing shows `#776633`, `#565` or `#444` text.
- [x] 1.3 Update the Task page theme row in `docs/DESIGN.md`. Verify it lists the new night values.
- [x] 1.4 Update TP-MEDIA-01, TP-SET-18, TP-CLOZE-10 and TP-THEME-04 in `docs/TASK_PAGE_TESTS.md` so that "teal" applies to day and sage to night. Verify the four cases match the spec.

## 2. Verification

- [x] 2.1 Make day and night screenshots of `eaw01` and `default.txt` on desktop and at 375px for the owner to approve the colors. Verify the screenshots are delivered.
- [x] 2.2 Run `.claude/skills/impeccable/scripts/impeccable detect --changed` and the style-reviewer agent; fix blocking findings.
- [x] 2.3 Run qa-tester until PASS, at the "look" level (the owner narrowed the scope: night colors and contrast, day mode identical to HEAD, console; no all-task comparison and no catalog walk). Verify qa-tester returns PASS.
