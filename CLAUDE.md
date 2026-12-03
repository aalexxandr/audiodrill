# Audiodrill

https://audiodrill.com helps people practise listening, speaking and vocabulary in foreign languages using real audio, video and text. Features include looping media fragments, a clickable transcript, cloze gaps, TTS (text-to-speech) reading, shadowing, dictation, vocab and translation, and voice games.

**Stack:** a static site in plain HTML, CSS and JavaScript, hosted on **Netlify** and served from the repo root as-is. There is no build step, `package.json`, bundler, framework, ES modules or test runner. Scripts are classic `<script>` tags that share one global scope.

## Hard rules

1. **Add no dependencies.** That means no npm packages, CDN `<script>`/`<link>` tags, web fonts, CSS/UI/icon libraries, build tools, linters, formatters or `package.json`, unless the user explicitly approves it for this change.
2. **Keep the architecture.** No ES modules, no framework and no rewrites. Shared code goes in `parts/*.js` as classic scripts. Code for a single page stays in that page's inline `<script>`. Group code in the existing namespaces (`gstore`, `tstore`, `uiblox`, …).
3. **Keep the code style.** Follow `docs/CODE_STYLE.md`: 2-space indent, `const` and arrow functions, single quotes, `elid`/`qsel`, and SCREAMING_SNAKE callback commands.
4. **Keep line endings.** Almost every file uses **CRLF**. The few LF exceptions are listed in `.editorconfig`, e.g. `parts/silence-detector.js` and `info/task-markup.txt`. The `.claude/hooks/keep-crlf.sh` hook restores CRLF after edits. Never normalise line endings across the repo.
5. **Keep diffs minimal.** Don't reformat, reindent, "tidy" or rename code you are not changing. Don't delete the owner's commented-out code unless the task says to.
6. **Keep the visual language.** UI work follows `docs/DESIGN.md`. Design, motion and UI-copy work go through the routed skills (see "Skills: when each one activates" below).
7. **Content is outside the repo.** Most tasks live on drmedia.netlify.app and other external hosts. Changes to the markup parser can break content you cannot see here. A change to how tasks render must be tested on **every task** in the local content snapshot (see "Task rendering changes" below).
8. **A push to `main` deploys to production** on Netlify. Never push, and never commit unless asked.
9. **A change is not done until `qa-tester` passes it in the browser.** See "Definition of done" below. A Stop hook enforces this.

## Map

| Path | What |
|---|---|
| `index.html` | Landing page. Redirects to `task.html` when there is a query string or any localStorage. Some keys go to `/words/` |
| `task.html` | The main Tasks app (~6300 lines: CSS, markup, two inline scripts) |
| `words/index.html` | Words explorer, voice games, shadow reading, TTS reader |
| `embed.html`, `demo-embed.html` | Embeddable voice game and its demo |
| `info/index.html` + `info/*.txt` | Info and help pages (`/info/?show=<name>`) |
| `404.html` | Client-side router for pretty paths (`/t/…`, `/m/…`, pasted YouTube URLs) |
| `_redirects` | Netlify short links and redirects |
| `parts/audiodrill-task.js` | Core shared library (`gstore`, DOM helpers, loading, markup parser, TTS/translation helpers) |
| `parts/shared.css` | CSS variables, night mode, utilities, shared components |
| `parts/*.js` | `bottom-bar` (menus/footer), `tts`, `stt`, `vocab`, `word-ref`, games, `silence-detector` (AudioWorklet) |
| `tasklist/*.txt`, `game/*.txt` | Built-in tasks (task markup) and voice games (game format) |
| `test/` | Manual scratch pages, not automated tests |
| `_content/` | Local snapshot of the external tasks (git-ignored), made by `.claude/scripts/fetch-content.py` |
| `.claude/scripts/` | `fetch-content.py` (download the snapshot), `compare-task-renders.py` (render every snapshot task on HEAD and on the working tree and compare), `task-page-regression.py` (the scripted pre-check of the Task page cases, plus the fixtures and stubs qa-tester uses to walk them) |
| `task-notes.md` | Owner's TODOs and ideas |

Docs:
- `docs/ARCHITECTURE.md`: pages, script load order, globals, the callback contract, URL params, localStorage, services, the task.html section map.
- `docs/CODE_STYLE.md`: the style rules.
- `docs/DESIGN.md`: the design system as built.
- `docs/CONTENT_FORMATS.md`: task markup, `dir.info`, game format, parser pipeline.
- `docs/KNOWN_ISSUES.md`: bugs, risks, dead files.
- `docs/TASK_PAGE_TESTS.md`: the Task page test cases that qa-tester uses after every Task page change (see "Task page changes" below).

**Before editing a file in `parts/`**, check which pages load it (ARCHITECTURE §2). A change there affects all of them.

## Running locally

```sh
python3 -m http.server 8000      # from the repo root; installs nothing
```

Open pages by their direct URLs, e.g. `http://localhost:8000/task.html?t=/tasklist/default.txt`, `/index.html?home`, `/words/`, `/info/?show=help`. The Python server does **not** apply `_redirects` or `404.html`. When you are testing routing, run `npx netlify-cli dev` ad hoc (never add it to the repo), or use a Netlify deploy preview.

Useful URL switches: `?nightmode=1`, `?home` (landing page despite localStorage), `?t=//en/…` (external drmedia task).

External tasks also load from localhost, since drmedia sends `Access-Control-Allow-Origin: *`. For offline work and regression tests, use the local snapshot: `python3 -I .claude/scripts/fetch-content.py` writes it to `_content/`, and `?t=/_content/en/a2/eaw/eaw01.txt` opens a task from it. Re-run the script to refresh the snapshot.

## Workflow

- **Non-trivial changes go through OpenSpec:**
  1. `/opsx:propose <idea>` writes the proposal, design, spec deltas and tasks.
  2. Review it.
  3. `/opsx:apply` implements it.
  4. `/opsx:archive` merges the spec deltas into `openspec/specs/`.

  The project rules are in `openspec/config.yaml`. The baseline specs in `openspec/specs/` describe current behaviour.
- **Edit site files only with the Edit or Write tools**, never with `sed`, `perl` or shell redirection. The CRLF hook and the QA gate only see Edit and Write.
- **Task markup changes:** use the `task-markup` skill, and update `info/task-markup.txt`.
- **Commits:** only when the user asks. Use the **`git-commit`** skill (Conventional Commits). This replaces the terse, prefix-less style of the history before December 2026. Project rules for the skill:
  - **Format:** `<type>(<scope>): <imperative summary, under 72 characters>`. Add a body for anything non-trivial: say *why* the change was made and what the user sees, not a list of the files touched.
  - **Types:** `feat`, `fix`, `refactor`, `perf`, `style` (formatting only), `docs`, `chore` (tooling, `.claude/`, `openspec/`, `.editorconfig`), `revert`. `test`, `build` and `ci` don't apply: there is no test suite, build or CI.
  - **Scopes:**

    | Scope | Area |
    |---|---|
    | `task` | `task.html` in general |
    | `player` | media playback and loops |
    | `cloze` | gaps and dropdowns |
    | `markup` | the task-markup parser |
    | `tts` | text-to-speech |
    | `stt` | speech recognition |
    | `vocab` | vocabulary and translation |
    | `words` | `words/` |
    | `games` | voice games and the embed page |
    | `info` | `info/` pages |
    | `landing` | `index.html` |
    | `routing` | `404.html` and `_redirects` |
    | `styles` | `parts/shared.css` |
    | `content` | `tasklist/` and `game/` text |
    | `agents` | `.claude/` |
    | `openspec` | `openspec/` |

    Leave the scope out if a change spans many of these.
  - **One logical change per commit.** Group by feature, not by file. Name the OpenSpec change in the footer when there is one, e.g. `Refs: openspec/changes/fix-known-bugs`.
  - **Commit a site change only after qa-tester has returned PASS** for it.
  - **Don't use `git add -p` or other interactive flags; they are not supported here.** Stage explicit paths.
  - Never use `--no-verify` or `--amend`, and never push: a push to `main` deploys.

### Skills: when each one activates

These skills are **mandatory triggers**. When the situation in the left column comes up, invoke the skill with the Skill tool **before** you start that part of the work, even if the user didn't name it. Run design skills in the main session, not in a subagent, so that they can ask the user questions directly.

| Situation (trigger) | Skill | What it is for here |
|---|---|---|
| **Choosing a visual direction**: a new surface with no existing pattern to follow, or the user asks for a palette, font, style or layout options. Also checking a new interaction against established UX patterns | **`ui-ux-pro-max`** | Palette and type options, comparing layout variants, UX guideline lookup (`scripts/search.py --domain ux`). Its answers are input; `docs/DESIGN.md` decides |
| **Reviewing or refining a screen**: planning a feature inside an existing page, critique, polish, "something looks off", weak focal point, broken rhythm, poor mobile readability | **`impeccable`** | `shape` (plan), `critique` / `audit` (review), `polish` (final pass), `layout`, `adapt`, `clarify`, `harden` |
| **Interactions and motion**: buttons, menus, dialogs, tooltips, popovers, transitions, hover/press states, anything animated | **`emil-design-eng`**; then **`review-animations`** on the finished motion | Fast response to input, correct easing and duration, `prefers-reduced-motion` support |
| **Writing or editing UI copy**: headings, descriptions, hints (`tip=`), toasts (`displayMessage` / `displayAlarmMessage`), info pages, button labels | **`humanizer`** | Remove AI-sounding phrasing while keeping meaning, facts and the Audiodrill voice |
| Work with Figma mockups: reading a design, design to code, pushing a screen to Figma | `figma:*` (global plugin): `figma:figma-design-to-code`, `figma:figma-use`, `figma:figma-generate-design` | Needs Figma authentication. Implement in this repo's stack and style, not the Figma code output |
| Scripted browser checks: multi-step flows, mobile and touch emulation, reduced motion, console capture | `webapp-testing` (Python Playwright, installed on this machine) | `qa-tester`'s main tool for scripted checks. Use the gstack `browse` CLI for quick one-off looks |
| Task markup and parser | `task-markup` | see `docs/CONTENT_FORMATS.md` |

**Order for a UI feature:**
1. `ui-ux-pro-max`, only if a new visual direction is needed.
2. impeccable `shape`.
3. `emil-design-eng` for the interactions.
4. `humanizer` for the copy.
5. Implement.
6. impeccable `polish` and `review-animations`.
7. The QA loop (see "Definition of done" below).

Record the design outcome in the `## UI/UX` section of the OpenSpec change's `design.md`:
- the decision and where it goes (file:line)
- the existing classes and variables it reuses
- its states: default, hover, focus, active, disabled, loading, error, empty
- mobile and night-mode behaviour
- reduced motion
- accessibility
- alternatives you rejected
- what qa-tester should check visually

**Project constraints override every skill's suggestions:**
- **Refinement, never redesign.** Every change refines the current look. App pages (tasks, words, embed) are impeccable's *Operate* mode, and info/help pages are *Read*. The landing page is *Persuade*, but its identity is still kept. A new visual direction (ui-ux-pro-max) only happens when the user asks for one.
- **`docs/DESIGN.md` is the brief, and it wins.** No web fonts: ui-ux-pro-max font pairings only matter if the user approves a font change, and Arial is the default. No CSS, UI, icon or animation libraries. Every color has a night-mode counterpart.
- **Motion is CSS only.** Use transitions, keyframes and the Web Animations API. Emil's examples use React and Motion; translate them. Never add Motion, GSAP or a similar library. Always add a `@media (prefers-reduced-motion: reduce)` fallback. Keep UI transitions under 200ms (see DESIGN.md).
- **Reuse first, and place new UI where similar UI already lives.** Task controls go in the settings panel or the left column. Per-word actions go in the chunk tooltip menu. Global navigation goes in the top menu (`uiblox`). Mobile actions go in `#top-mobile-box`. Hover-only UI needs a tap alternative. Don't add steps to the learner's core loop of listen, replay, repeat and check.
- **The Audiodrill voice (for `humanizer`):** plain, practical and friendly. Address the learner as "you", use short sentences and concrete verbs, and say what to do next. Examples: "Enter the text first", "Try a different voice in Settings", "For voice input, allow microphone access in your browser". Don't use marketing language. Keep feature names as they are: Tasks, Words & phrases, shadow reading, voice games.
- **`humanizer` applies to UI copy only.** Never rewrite learning content (`tasklist/`, `game/`, external tasks) or quoted examples in `info/task-markup.txt`.
- **Off-limits without an explicit request:**
  - impeccable `bolder`, `overdrive`, `delight`, `live`, `generate`, `document` (it would overwrite DESIGN.md) and `init` (it creates PRODUCT.md)
  - ui-ux-pro-max `--persist` and `--design-system` output files
- If impeccable asks for `PRODUCT.md`, tell the user and continue on the existing implementation.
- impeccable details:
  - Telemetry is off (`.impeccable/config.json`).
  - Arial is whitelisted for the detector.
  - impeccable's own edit hooks are not installed. Run the detector manually: `.claude/skills/impeccable/scripts/impeccable detect --changed`.

### Definition of done: the test-and-fix loop

A change to site files (HTML, JS, CSS, `tasklist/`, `game/`, `info/*.txt`, `_redirects`) is **done only when the `qa-tester` agent returns PASS for the exact current state of the files.**

1. Implement the change.
2. Run the `style-reviewer` agent and fix its blocking findings.
3. Run the **`qa-tester`** agent. Tell it what changed and what it should do (or name the OpenSpec change). It tests in a real browser and returns PASS, or FAIL with a bug list. For a Task page change it also runs the catalog pre-check and walks the affected areas (see "Task page changes" below).
4. **FAIL:** fix every blocking bug, changing only what each bug needs. Then go back to step 3. qa-tester re-runs the whole test plan, not only the fixed bugs. Repeat until you get **PASS**.
5. **PASS:** qa-tester records it with `.claude/hooks/qa-gate.sh mark`. Report the result to the user, including any *not verified* and *pre-existing* items. Add pre-existing bugs to `docs/KNOWN_ISSUES.md`, and don't fix them in this change.

The **Stop hook (`.claude/hooks/qa-gate.sh check`) enforces this rule.** If an agent edited site files and the current state has no PASS, the turn cannot end. Never run `qa-gate.sh mark` yourself; only qa-tester does that. The only exit is to escalate: if a bug cannot be fixed without the user (it needs a decision, it is out of scope, or it still fails after 3 fix attempts), run `.claude/hooks/qa-gate.sh escalate "<reason>"` and explain the situation to the user. Check the gate with `.claude/hooks/qa-gate.sh status`.

### Task rendering changes: test on every task

If a change can affect how a task looks or behaves once it is loaded, then testing after the implementation must cover **every task in the local content snapshot** (`_content/`), not only a sample. This covers changes to:
- the markup parser: `parseTaskText`, `processTaskMedia` / `processTimeStamps`, `applyDirInfo`, `parseTextFile`, `makeTestForm`, `parseXTag`, `highlightText` and its helpers, `parseAccentTag`, `parseXswitch`
- task setup: `taskTextHandler`, `analyzeXvars`, `afterTaskLoaded`, `gstore.taskParts` (`:section:`), `handlePairedLines`
- loading: `loadElementFromURL`, `loadElementWithText`, `loadHtmlTaskByURL`, `getNewURL` / `adjustUrl`, `fetchDirInfo` / `getDirInfoKey`, episode navigation
- CSS that task content uses: any existing selector or utility class in `parts/shared.css` or the `task.html` `<style>` block. Tasks use classes such as `font-80pc`, `border-lgray` and `rounded` in their own HTML, so renaming or removing one breaks content.

How:
1. Before you hand the change to qa-tester, make sure `_content/` exists. If it doesn't, run `python3 -I .claude/scripts/fetch-content.py`. The script retries network errors. If it still exits with a `WARNING` and code 2, the snapshot is incomplete: run it again.
2. Tell qa-tester that this is a task rendering change, and list every difference you expect, e.g. "`{{foo:…}}` now renders as a button". qa-tester runs `.claude/scripts/compare-task-renders.py`, which renders every snapshot task on the baseline (HEAD) and on the working tree.
3. Any difference you did not list, any new console error, and any task that stops loading counts as a regression, so the result is FAIL.
4. The usual checks still apply on top: `info/task-markup.txt`, the affected pages, mobile and night mode.

If you are unsure whether a change touches rendering, treat it as if it does.

### Task page changes: pre-check and affected areas

`docs/TASK_PAGE_TESTS.md` holds the test cases for every feature, control and hotkey of the Task page as it works today. **Every change that can affect the Task page ends with qa-tester running the scripted pre-check and walking the cases of the affected areas by hand.** The whole catalog is walked **only when the user asks for it** (it costs a lot of tokens), for example after a large redesign stage. The rule applies to changes to:
- `task.html`;
- a file it loads: `parts/audiodrill-task.js`, `parts/bottom-bar.js`, `parts/tts.js`, `parts/stt.js`, `parts/vocab.js`, `parts/word-ref.js`, `parts/silence-detector.js`, `parts/shared.css`;
- `tasklist/default.txt`, `tasklist/live-radio.txt`, `tasklist/live-tv.txt`;
- the catalog itself or `.claude/scripts/task-page-regression.py`.

How:
1. Tell qa-tester that this is a Task page change, and name the affected catalog areas (`LOAD`, `MEDIA`, `SET`, …). Include every area that shares markup, CSS or functions with the change; if unsure, include it. List the case IDs whose expected result the change alters on purpose, and update those cases in the catalog in the same change. A redesign that only moves or restyles controls alters no expected result; if the script then fails only because a control moved, update its selector map `SEL`.
2. qa-tester follows the catalog's section 1:
   - it runs the script on the working tree and on HEAD as a fast pre-check of the `auto` cases;
   - it walks by hand **every case of the affected areas** (all types), with the script's session helper for fixtures and stubs;
   - it walks by hand every failing `auto` case, wherever it is;
   - it names the areas it walked and the areas it did not. For a full walk the user asked for, it walks every `agent`, `device` and `visual` case.
3. Any case that behaves as expected on HEAD and differently after the change, and is not on your list, is a regression, so the result is FAIL. So is a new console error.
4. A new control or feature gets its own cases and an Inventory row in the catalog in the same change.

## Skills and agents

Project skills:
- Third-party skills: `impeccable`, `ui-ux-pro-max`, `emil-design-eng`, `review-animations`, `humanizer`, `webapp-testing`, `git-commit`. They are vendored (see `.claude/skills/VENDORED.md`), and the routing table above says when each one activates.
- `openspec-*`, via `/opsx:*`.
- `task-markup`.
- `verify-in-browser`: the browser checklist that qa-tester follows.

Project agents:
- `qa-tester`: browser testing; it reports only. It always runs on Sonnet (set in its frontmatter), whatever model the main session uses. Don't override it with a stronger model.
- `style-reviewer`: the code rules.
- `impeccable-*`: helpers that the impeccable skill launches itself.

Useful global skills:

| When | Skills |
|---|---|
| Review a plan or proposal | `plan-eng-review` (architecture). For design, use impeccable `critique` |
| Figma mockups | `figma:*` (global plugin) |
| After implementing | the `qa-tester` agent (required); `browse` for quick manual checks |
| Debugging | `investigate` |
| Before committing | `code-review`, `simplify` |
| Browser API docs (Web Speech, YouTube IFrame API, AudioWorklet, MediaRecorder) | `context7-mcp` |

Don't use `design-consultation` (it invents a new design system), `design-html` (it adds a library), or `ship` / `land-and-deploy` (this repo has no CI or PR flow). For design, the routed skills above replace `plan-design-review` and `design-review`.
