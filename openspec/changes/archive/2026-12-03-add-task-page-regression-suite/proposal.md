# Proposal

## Why

`task.html` is about to be redesigned and reworked step by step. It is ~6300 lines with dozens of controls, and the repo has no automated tests. Today each change is checked only by qa-tester's ad-hoc test plan, which covers the changed feature and its immediate neighbours. A redesign touches markup and CSS that many features share, so it can quietly break a button, a hotkey or a playback mode that nobody thought to retest. We need a fixed, precise regression contract for the Task page. It must cover every feature and control that exists today, and it must be re-run in full after every change to the page, so that behaviour stays exactly as it is now.

## What Changes

- **New test-case catalog** `docs/TASK_PAGE_TESTS.md`, written for the **qa-tester AI agent** to walk itself in a browser. It holds characterization test cases for every user-facing feature, control and hotkey of `task.html` as it behaves at HEAD on 2026-12-03. Each case has:
  - a stable ID (`TP-<AREA>-NN`) and a priority;
  - its fixture or URL, exact steps and an exact expected result;
  - an execution type: `auto` (also scripted), `agent` (the agent walks it with the session helper), `device` (needs a real microphone, real voices, YouTube or live streams) or `visual` (compare baseline and changed screenshots).
  The catalog opens with the instructions for the agent (servers, tools, verdict, maintenance) and an inventory table that maps every control on the page to its cases. The cases were found by using the page in a real browser.
- **Helper script** `.claude/scripts/task-page-regression.py` (Python Playwright, already installed). It is a support tool for the agent, not the test suite:
  - it runs the `auto` cases on the changed and baseline servers as a fast pre-check;
  - it serves the fixtures and replaces Web Speech and third-party services with stubs;
  - its `session()` helper gives the agent the same setup for walking the other cases by hand;
  - it produces the screenshot set for the `visual` cases.
  *Revised during apply:* the user asked for cases and instructions that the AI tester runs itself, not for an automated suite. The script was already written; it stays as the pre-check and helper, and was not extended further.
- **Instructions updated** so the suite becomes part of the definition of done for any change that can affect the Task page:
  - `CLAUDE.md`: a new "Task page changes: walk every test case" section (when it triggers, how to run it, what counts as a failure), plus a row in the Map table.
  - `.claude/agents/qa-tester.md`: a procedure step that walks the whole catalog (script pre-check, then every `agent`, `device` and `visual` case, and the failing or affected `auto` cases by hand) and reports the totals. Any regression means FAIL.
  - `.claude/skills/verify-in-browser/SKILL.md`: a row in the "Choose the pages" table.
  - `openspec/config.yaml`: a `tasks` rule so that every future change touching the Task page ends with a full suite run.
- **Maintenance rule**: a change that *intends* to alter Task-page behaviour must update the affected cases in the same change and list them in its proposal. A redesign that only moves or restyles a control updates the script's selector map, not the expected results.

No site file changes: `task.html`, `parts/` and the content files stay untouched.

## Capabilities

### New Capabilities

None. This is QA tooling and documentation. It adds no product behaviour, so the change sets `skip_specs: true`. The suite's own acceptance criteria are in `design.md`.

### Modified Capabilities

None. The cases describe today's behaviour. Where it already has a spec (`media-player`, `cloze-exercises`, `vocab-translation`, `tts-stt`, `ui-settings`, `task-loading`, `task-markup`), the catalog cites the requirement it checks. It does not change any requirement.

## Impact

- **New files:** `docs/TASK_PAGE_TESTS.md` and `.claude/scripts/task-page-regression.py`.
- **Also edited:** `docs/KNOWN_ISSUES.md` (the quirks Q1–Q7 found while writing the cases).
- **Edited files:** `CLAUDE.md`, `.claude/agents/qa-tester.md`, `.claude/skills/verify-in-browser/SKILL.md`, `openspec/config.yaml`, and the Map in `docs/ARCHITECTURE.md` §9 (`test/` is not automated; point to the new suite).
- **Shared parts:** no `parts/*.js` file and no `parts/shared.css` is changed. The suite *tests* `task.html` together with everything it loads (`parts/audiodrill-task.js`, `bottom-bar.js`, `tts.js`, `stt.js`, `vocab.js`, `word-ref.js`, `shared.css`). So a change to any of those parts triggers a suite run, in addition to the checks of the other pages that load them.
- **Dependencies:** none added to the site. No npm, CDN or `package.json`. The runner uses Python 3 and Playwright, which are already installed on this machine and already required by `.claude/scripts/compare-task-renders.py`. No fixture binaries are committed: the audio fixture is generated at runtime.
- **Cost:** a full `auto` run should take a few minutes, and up to twice that with `--baseline`. It adds time to every Task-page change. That is the point of the change.
- **Netlify:** the repo root is served as-is, so the new files are publicly reachable, like the existing `.claude/scripts/` and `docs/`. They contain no secrets.

## Out of scope

- Changing any behaviour of `task.html` or fixing bugs found while writing the cases. Defects found are recorded in `docs/KNOWN_ISSUES.md` and marked in the catalog as *current behaviour, known issue*. They are not fixed here.
- Other pages (`words/`, `embed.html`, `info/`, `index.html`, `404.html`). They keep their current checks, and only the parts of them that the Task page links to are touched (for example, that a menu link points to the right URL).
- Pixel-diff visual regression. A redesign changes pixels on purpose, so screenshots are produced for human review and not compared automatically.
- CI, git hooks or a change to the Stop hook. The suite is enforced through the instructions and qa-tester, the same way `compare-task-renders.py` is.
- Automating what cannot run headless and offline: real microphone and speech recognition quality, real TTS voices, YouTube IFrame playback, live HLS/radio streams, Google Translate widget, third-party sites opened in new tabs (only the URL they open is checked). These are `manual` cases.
- Rendering of every external task. That remains `compare-task-renders.py`'s job, and the suite does not duplicate it.

## Revision: cost (2026-12-03)

The user replaced the "full walk after every change" rule, to save tokens. After a Task page change qa-tester now runs the scripted pre-check and walks the affected areas and any failing `auto` case. The whole catalog is walked only when the user asks. This supersedes any earlier statement in this file that every case runs on every change. Risk accepted: a break outside the affected areas, in a case the script does not cover, can go unnoticed until the next full walk.
