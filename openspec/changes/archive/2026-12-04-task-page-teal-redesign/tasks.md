# Tasks

## 1. Preparation

- [x] 1.1 Confirm `episode-page-layout` is committed (ask the owner); verify with `git status` that no earlier site changes are pending.
- [x] 1.2 Run impeccable `shape` and `emil-design-eng` on the chosen direction and record any change in design.md `## UI/UX`; verify the section is updated.

## 2. Theme and cards

- [x] 2.1 Add the day and night color variables of design.md D5 to the `task.html` style block and apply them to page, cards, text and headings; verify `eaw01` in both modes and that `words/` looks unchanged.
- [x] 2.2 Style gaps and dropdowns amber, keeping correct and wrong feedback distinct; verify by answering one gap each way and with "view gaps".
- [x] 2.3 Style the closed settings control as a full-width card header with `gstore.settingsIcon`, the open panel as a card, and the episode nav to match; verify open, close, reload, and that no header bar was added.

## 3. Rows and buttons

- [x] 3.1 Add the row-building step of design.md D1-D4 to `task.html`; verify on `eaw01` that lines 1-15 and the later lists become rows, wrapped text hangs correctly, and a task without numbered playable lines has identical `innerHTML`.
- [x] 3.2 Restyle cue and speak buttons and extend `markCuePlaying` to highlight the row; verify highlight moves between cues and clears on Escape.
- [x] 3.3 (2026-12-04: translation tip, checked with a stubbed translation service, and text-to-cloze gap mode verified on rows; "gap maker" read as that mode, the external /gapper site does not use rows.) Verify text features on rows: speak button, word click, translation tip, line reader, vocab, gap maker, collapsible block, an RTL task, and `{x-paired-lines}`.
- [x] 3.4 Adjust rows and buttons for 700px and below; verify at 375px with no horizontal scroll and 32px targets.

## 4. Docs

- [x] 4.1 Update `docs/DESIGN.md` (colors, rows, buttons) and verify the rows name file and selector.
- [x] 4.2 Update the affected cases in `docs/TASK_PAGE_TESTS.md` (appearance cases in VISUAL, THEME, MEDIA, SET, EPI), add cases for rows with Inventory rows, and adjust `SEL` in the pre-check script only if a control moved; verify the edited script cases run.

## 5. Verification

- [x] 5.1 (2026-12-04: `polish` run, detector clean on changed lines, `/review-animations` run by the owner and its two findings fixed.) Run impeccable `polish`, then `impeccable detect --json --changed`; ask the owner to run `/review-animations`; verify new findings on changed lines are fixed.
- [x] 5.2 Run the `style-reviewer` agent and fix blocking findings.
- [x] 5.3 Ask the owner whether to compare every task in `_content/` (`.claude/scripts/compare-task-renders.py`); CLAUDE.md requires it for rendering changes, and the owner has said not to run full passes unasked. Record the answer here. (Answer, 2026-12-04: test only the specific changes; no all-task comparison.)
- [x] 5.4 Run `qa-tester` on the specific changes only (task rendering and Task page change; expected differences: theme, cards, rows, buttons, highlight; areas MEDIA, SET, EPI, THEME, RESP, VISUAL checked for the changed items, day and night, desktop and 375px, console) and repeat until PASS.

## Workflow follow-up

- Commit only when the owner asks; never push.
- Archive with `/opsx:archive` after review.

## 6. Second round

- [x] 6.1 Centre play and pause glyphs; verify the button and text boxes are identical before and during playback.
- [x] 6.2 Stop `show-settings` opening the panel and update `docs/CONTENT_FORMATS.md`; verify a fresh profile on `eaw01` starts closed and a reopened panel survives reload.
- [x] 6.3 Lay out the episode navigation as in the mock-up; verify desktop and 375px.
- [x] 6.4 Style the overlay message; verify day, night and its close button.
- [x] 6.5 Style the practice tips blocks and their sections; verify opened, day and night.
- [x] 6.6 Move the video size controls under the video with labels; verify each button, hidden at 700px and for audio.
- [x] 6.7 Update `docs/DESIGN.md` and cases TP-SET-01, TP-SET-13, TP-SET-15, TP-EPI in the catalog and script; verify the scripted ones (SET-01, SET-13) pass; SET-15 is walked by hand.
- [x] 6.8 Run `style-reviewer`, then `qa-tester` on these changes only until PASS.

## 7. Settings panel

- [x] 7.1 Lay out the basic settings as rows; verify order and ids unchanged.
- [x] 7.2 Theme switches, sliders, inputs and selects; verify they still work.
- [x] 7.3 Style "Advanced settings", "Looping" and "Pause"; verify opened.
- [x] 7.4 Verify night mode and 375px with no horizontal scroll.
- [x] 7.5 Verify the `shadowing.txt` tips still point at their controls.
- [x] 7.6 Update `docs/DESIGN.md` and affected catalog cases.
- [x] 7.7 Run `style-reviewer`, then `qa-tester` on these changes only until PASS.

## 8. Fourth round

- [x] 8.1 Level the countdown with the overlay text.
- [x] 8.2 Move the overlay close button off the edge; verify desktop and 375px.
- [x] 8.3 Make collapsible titles clickable with a hover effect; verify task blocks, "Practice tips" with its sections and "Text action", day, night and 375px.
- [x] 8.4 Verify speech on click, translation and gap modes work as before.
- [x] 8.5 Settings header: arrow at the right edge, hover inside the row, no ×; verify open, close and reload.
- [x] 8.6 Update `docs/DESIGN.md`, the catalog (TP-SET-01 and cases for collapsible titles) and the script selector.
- [x] 8.7 Run `style-reviewer`, then `qa-tester` on these changes only until PASS.

## 9. Fifth round

- [x] 9.1 One hover surface for title and arrow; verify open and close.
- [x] 9.2 Theme the input fields and "Start practicing".
- [x] 9.3 Match the cards.
- [x] 9.4 Verify day, night and 375px.
- [x] 9.5 Update `docs/DESIGN.md` and the catalog.
- [x] 9.6 Run `style-reviewer`, then `qa-tester` on these changes only until PASS.

## 10. Sixth round

- [x] 10.1 Recolor unanswered gaps and dropdowns per design.md D12, including hint placeholders; verify day and night.
- [x] 10.2 Style correct, wrong and focus states; verify by answering one gap each way, one dropdown, and with "view gaps".
- [x] 10.3 Verify 375px with no horizontal scroll and unchanged gap widths.
- [x] 10.4 Update `docs/DESIGN.md` and the affected catalog cases.
- [x] 10.5 Run `style-reviewer`, then `qa-tester` on these changes only until PASS.
