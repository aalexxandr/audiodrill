# Tasks

The catalog `docs/TASK_PAGE_TESTS.md` is written for the qa-tester AI agent to walk itself in a browser. The script `.claude/scripts/task-page-regression.py` is its helper: a pre-check of the `auto` cases, plus fixtures, stubs and screenshots. Cases are found by using the page in a real browser, not only by reading code. Questionable current behaviour is asserted as it is, marked as a known quirk and added to `docs/KNOWN_ISSUES.md`. No site file (`task.html`, `parts/`, `tasklist/`, …) is edited in this change. (Revised during apply; see design.md, "Revision".)

## 1. Helper script

- [x] 1.1 Create `.claude/scripts/task-page-regression.py`. It includes the docstring, the CLI, the `@case` registry, the `SEL` selector map, assertion helpers, a fresh context per case, one retry with `flaky` reporting, `results.json` + `report.md`, and exit codes 0/1/2.
- [x] 1.2 Add the offline layer:
  - the generated WAV and the `FX` fixtures, routed by URL-path predicate;
  - third-party requests blocked;
  - stubs for MyMemory, `speechSynthesis` (`window.__tts`), `SpeechRecognition` (`window.__sttSay`) and `print`;
  - clipboard, microphone and download permissions.
- [x] 1.3 Implement the `auto` cases explored before the change of direction: LOAD, URL, START, HDR, DND, MEDIA, ADV, STREAM, SET, WORD, TRANS, VOCAB, CLOZE and TTS (126 cases). All pass on HEAD.
- [x] 1.4 Add `session()` and `CHROMIUM_ARGS`, so that qa-tester can walk cases by hand with the same fixtures and stubs. Accept the case types `auto|agent|device|visual` in the catalog check. Fix the inventory parser for the "## 4. Inventory" heading.

## 2. Catalog for the AI tester

- [x] 2.1 Write `docs/TASK_PAGE_TESTS.md` section 1: how qa-tester runs it (two servers, script pre-check, walking `agent`/`device`/`visual` cases with the session helper, what the stubs do, the verdict, maintenance).
- [x] 2.2 Write the case format, the fixtures quoted in full, and the Inventory table. Verify with `--inventory`: 0 controls missing; the deliberate exclusions are listed with reasons.
- [x] 2.3 Write every case. There are 192, each with exact steps and expected results checked in the browser:
  - LOAD, URL, START, TIPS, HDR, DND, MEDIA, ADV and STREAM;
  - SET, PERSIST and THEME;
  - WORD, TRANS, VOCAB and CLOZE;
  - TTS, STT and REC;
  - EPI, MENU, KEY, RESP, HEALTH and VISUAL.
  Verify that the catalog check passes: every `auto` ID exists in both the catalog and the script, with the same priority.
- [x] 2.4 Record the quirks Q1–Q7 in the catalog (§6) and in `docs/KNOWN_ISSUES.md`, with `file:line`.

## 3. Instructions

- [x] 3.1 `CLAUDE.md`: the "Task page changes: walk every test case" section, the Docs and `.claude/scripts/` entries, and the Definition of done step 3.
- [x] 3.2 `.claude/agents/qa-tester.md`: step 4 "Task page change: walk the whole case catalog", and the report line.
- [x] 3.3 `.claude/skills/verify-in-browser/SKILL.md` (a table row), `openspec/config.yaml` (a `rules.tasks` line) and `docs/ARCHITECTURE.md` §9. Verify that `openspec validate add-task-page-regression-suite` passes.

## 4. Run it

- [x] 4.1 Run the script on HEAD against HEAD (the working tree and a worktree). Expect 0 regressions and no flaky case.
- [x] 4.2 Run the `style-reviewer` agent on the diff and fix its blocking findings.
- [x] 4.3 Run the `qa-tester` agent and have it walk the **whole catalog** on HEAD as written. Fix every catalog step that it reports as ambiguous, wrong or out of date, and re-run it until it reports PASS with every case walked.
  - **Closed by the user on 2026-12-03 without a final PASS** (a full walk costs too many tokens). What was done: one full walk (FAIL on catalog wording only, no regressions), the fixes, and a re-walk of the 12 fixed cases (all match). The final full re-walk was stopped. The next Task page change gives the first full confirmation.

## Workflow follow-up

- Archive with `/opsx:archive` after review. No spec deltas (`skip_specs: true`).
- Commit with the `git-commit` skill only when the user asks. Use `docs` for the catalog and `KNOWN_ISSUES`, and `agents` for the `.claude/` files, plus `Refs: openspec/changes/add-task-page-regression-suite`.
