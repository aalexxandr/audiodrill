# Design

## Context

See `proposal.md` for the motivation. The facts that shape the approach:

- **No test infrastructure in the site**, and none may be added (no `package.json`, no npm, no CDN). The project already has a Python Playwright tool outside the site: `.claude/scripts/compare-task-renders.py`, which qa-tester runs for task-rendering changes. Python 3 and Playwright (Chromium) are installed on this machine.
- **The page depends on the network and on hardware.** Most tasks come from drmedia, and media comes from YouTube or remote files. It also uses MyMemory for translation, Web Speech for TTS and STT, the microphone, the Google Translate widget, Firebase and live HLS streams. Headless Chromium has no TTS voices and no microphone.
- **Findings from exploring the page in the browser at HEAD** (local server, Playwright, 1280×900 and 375×812):
  - A task with `<x-vars audio=…>` and `m:ss-m:ss` line prefixes renders cue buttons. Clicking a cue plays the HTML player from the cue start, fills `#ReplayFrom`/`#ReplayTo`, marks the cue as playing, and pauses at the cue end, then loops with the pause factor. A generated WAV served through `page.route` works as the media source, so playback can be tested offline.
  - Clicking a word speaks it (Web Speech, the context language). Selecting text (double-click) positions `#chunk-tooltip-menu` above the selection. Hovering the translate button fills Google/Bing/DeepL links for the target language and asks MyMemory. Escape moves the tooltip off-screen (`top: -100px`).
  - Gaps: focusing a hinted gap (`r__`) strips the underscores and keeps the hint letters, so typing appends to them. Enter or blur marks the gap `green` or `red`. The "Toggle gaps" switch shows the answers (`view-cloze-answers`) and restores the learner's input when it is turned off. Dropdowns mark `green`/`red` on change.
  - `#task-header` is shown only when the task has no `<x-vars>` or sets `task-title`. Ctrl+Shift+E toggles it and opens the editor.
  - Header icons: **Aa** opens the editable infopage with the task source, and ✔ re-renders the task. **New task** opens a URL field plus a transcript area, and ✔ builds a task with one cue per timestamp line. **Share** copies `https://audiodrill.com?l=<base64>`. **Download** saves `audiodrill task <date>__<time>.txt` starting with `original-url=`. **Print** calls `window.print`. **🗣** opens `#tts-overlay-controls` with six modes; the three shadow modes are hidden when STT is unsupported.
  - Settings: the left "Settings" tag toggles `#playerManualControls` and persists `showSettings`. "Advanced settings" expands `#loop-advanced`. The ⋮ menu → Settings, or Ctrl+`,`, opens `#top-controls`, which closes on Escape or an outside click. Shift+F11 toggles night mode (`body.night-mode`, `localStorage.nightMode`).
  - At 375 px the page has no horizontal overflow, the player is pinned at the top and the header icons stay reachable.
  - A behaviour that looks questionable is still recorded as it is. For example, after **New task**, **Download** still saves the source of the previously edited task. Such items get a "current behaviour, known issue" note and are added to `docs/KNOWN_ISSUES.md`. They are not fixed in this change.

## Goals / Non-Goals

**Goals:**
- Every control in `task.html`'s markup, in the menus `bottom-bar.js` injects into the page, and in the generated task UI (cue buttons, TTS buttons, gaps, dropdowns, switches, tooltip, overlays, episode bar) is covered by at least one case. Every hotkey in `handleKeyEvent` and every URL parameter in `analyzeURLParams` is covered too.
- The cases are precise enough that two testers, or the script and a tester, reach the same verdict. They name exact values, classes or visible text, and exact URLs.
- The automated part runs offline, deterministically, in a few minutes, and against two servers (baseline and changed) to separate regressions from pre-existing failures.
- A redesign can change DOM structure and looks without rewriting expectations: selectors live in one place.

**Non-Goals:**
- No assertion on exact pixels, colors or layout coordinates, except where behaviour depends on them: no horizontal overflow at 375 px, the tooltip lies within the transcript box, an overlay does not cover the control it belongs to.
- No load or performance testing, and no cross-browser matrix. Chromium only; Safari- and Firefox-specific behaviour is a `manual` note where the code branches on it.

## Decisions

> **Revision (2026-12-03, during apply).** The user clarified that the deliverable is a set of cases and instructions that the **AI tester agent executes itself**, not an automated suite. So the catalog is the primary artifact and is written as step-by-step instructions for qa-tester. The script, already written at that point, is kept as a pre-check of the `auto` cases and as the provider of fixtures, stubs and screenshots (`session()`, `SEL`, `FX`). It is not extended further. New cases are `agent`, `device` or `visual`; the old `manual` type became `agent` (walkable in a stubbed browser) or `device` (needs real hardware or network). Where a decision below says "the runner runs every case", read "qa-tester walks every case, starting with the runner's pre-check".

### 1. Two artifacts: a human catalog and a runner, linked by case ID

`docs/TASK_PAGE_TESTS.md` is the source of truth. The script implements the `auto` cases and reports results by the same IDs. *Alternative:* the script as the only artifact. Rejected: the manual and visual cases (microphone, real voices, YouTube, streams, look and feel) need a written procedure, and the owner reviews a document more easily than code.

Catalog layout:
1. **How to run**: serving, the script command, and the manual pass.
2. **Inventory**: one row per control, hotkey or URL parameter, with its location (`id` or a description), what it does and the covering case IDs. It is built from the markup (`task.html:961-1048`, `:2495-2800`), `bottom-bar.js`, `handleKeyEvent`, `analyzeURLParams`, `analyzeXvars` and the generated UI found in the browser. Every row must have a case.
3. **Fixtures**: the fixture tasks and media, quoted in full so that manual testers can use them too.
4. **Cases**, grouped by area. Format per case:
   ```
   ### TP-CLOZE-03 · Toggle gaps shows answers and restores input   [P0 · auto]
   Spec: cloze-exercises / Viewing answers
   Pre: fixture FX-MAIN loaded, desktop, day mode
   Steps: 1. … 2. …
   Expect: … (exact classes / values / text)
   Notes: current behaviour quirks, NOT VERIFIED conditions
   ```
5. **Known quirks**: current behaviour that looks wrong. Each one is asserted as-is and cross-linked to `docs/KNOWN_ISSUES.md`.

Priorities: **P0** is the core learner loop (load, play or loop a fragment, click to hear, gaps, settings that drive playback). **P1** is every other control. **P2** covers cosmetic and rare paths. Every priority runs on every change; priority only orders the triage of failures.

### 2. Area breakdown (the coverage map)

IDs are `TP-<AREA>-NN`. Areas, with what each must cover:

| Area | Covers |
|---|---|
| `LOAD` | `?t=` (repo path, `/_content/` path, `//` drmedia mapping as a URL assertion only), `?l=` base64, `?txt=` (with `lang/` prefix, `-`, `--`, `~~`), `?m=`, a missing or 404 task, the loading cover and spinner going away, document title, `<x-vars>` options (`task-title`, `task-icons`, `doc-title`, `video-size`, `r`, `speed`, `lang`, `show-settings`, `hide-settings`, `no-practice-tips`, `font-size`) |
| `URL` | playback parameters `s`, `e`, `c`, `r` (incl. `r=0`), `speed`, `pause`, `lang`, `tlang`, `video-size`, `record`, `stt`, `nightmode`, `from-words` |
| `START` | the default start page (`tasklist/default.txt`): textarea + media URL + **Start practicing**, the three sample buttons, collapsible blocks, the inline URL field and local-file link, the `{{arrow:…}}` pointers, internal links |
| `HDR` | header icons: new task (YT-style editor, ✔/✖), open task file (`#open-task`, `.txt` and multiple files), edit **Aa** (✔ saves and re-renders, ✖ discards, unchanged ✔ is a no-op), print, download (filename pattern and content), share (clipboard and toast), 🗣 read lines, task title |
| `MEDIA` | HTML audio/video loading from a task, from `?m=`, from the URL field and from a local file; cue click → play from start, stop at end, loop count (`rep-num`), infinite loop, pause factor; multi-cue (`max-cues`); the play/stop button; Escape stops; switching cues while playing; YouTube cue → `manual` |
| `ADV` | Advanced settings: From/To fields and their time-copy knobs, play/stop of a manual fragment, copy start/stop (and Shift+click), share fragment (URL pattern; "No video/audio to share" when there is no media), hop back/forward and `time-shift` (Alt for ×7), time mark 🕑, loop threshold + "loop long fragments" switch, min silence, pause factor slider + label text, post-recording actions field, play-muted switch (hides `#pause-box`), media URL field + 🔍, local file link |
| `SET` | the left Settings tag open/close + `showSettings` persistence, top settings (⋮ → Settings, Ctrl+`,`, close ×, Escape, outside click), master speed slider → player `playbackRate`, replay speed factors, speech language select, voice select + voice test, TTS-on-click switch (turning it off also turns off dictionary audio), dictionary-audio switch, translate-to select, text action (Ask-AI) settings, font size, vocab settings, speech recording switch, video resizer |
| `WORD` | click a word → TTS of that word in the context language; Ctrl+click → whole sentence; `<))` line buttons and `tts-speak-task` buttons; selection → tooltip positioned within the transcript; tooltip buttons: speak, Ask AI (opened URL), Google search (opened URL), translate (hover → MyMemory result + Google/Bing/DeepL links, target language select; click → Google Translate URL), add-to-vocab; Escape or outside click hides the tooltip; no tooltip for a selection outside the transcript or in a textarea |
| `VOCAB` | add to vocabulary flow, meaning input + Enter, vocab mode (Ctrl+`.`), vocab persistence, `{x-vocab}` |
| `TRANS` | `tstore.transl` order (cache → task vocab → MyMemory, stubbed), `tlang` and `translLangCode` persistence, `{x-transl}` / paired `:section:` translation, the overlay translate button |
| `CLOZE` | gap with hint, without hint, with alternatives (`a/b`, `a\b`), case and punctuation normalisation, Enter vs blur, re-focus clears colour, dropdown correct/incorrect/re-open, Toggle gaps on/off with and without user input, text-to-cloze mode (`text-cloze`) |
| `TTS` | 🗣 / ⋮ → Play lines / Ctrl+click opens the overlay; each of the six modes; play/pause, previous/next buttons and Shift+←/→, overlay speed slider, translate button, settings button (when settings moved to top), close ×; line marking; with TTS-on-click off the overlay does not open; shadow modes hidden without STT; dictation box in shadow modes |
| `STT` | mic/voice input into gaps and the dictation box, the special-keys toolbar, `?stt`. Runs with a stubbed `SpeechRecognition` where possible, and as `manual` with a real microphone |
| `REC` | speech recording switch, record → playback with post-recording actions `U,O,U`, `?record=1`. `manual` (microphone) |
| `EPI` | `dir.info`: episode bar (prev/index/next), `{txtN}` substitution, folder `x-vars`, doc-title; first/last episode bounds; the `<folder>/dir.info` 404 is not an error |
| `STREAM` | live radio/TV lists, the `(stream: …)` link loads into the player, the `x-audio-box` close, Pause extender. `manual` (network) |
| `DND` | drag a `.txt` → task; drag a media file → player; the drop zone appears and hides |
| `MENU` | ⋮ top menu: every link's `href`, Help → infopage, Play lines, Settings, close; footer links (`href`s), night/day button, Translate-this-site present; infopage close × |
| `KEY` | every branch of `handleKeyEvent`: Escape, Shift+F11, Ctrl+`,`, Ctrl+`.`, Shift+←/→, Right Ctrl / Right Meta (hop back while playing), Ctrl/⌘+Shift+E, Enter in vocab meaning |
| `THEME` | night mode via switch, hotkey, `?nightmode=1` and the stored value; applied before first paint (no flash: `body` has the class at `DOMContentLoaded`); `data-themeable` elements switch |
| `RESP` | 375×812 touch: no horizontal overflow, player pinned, settings reachable, the tooltip appears on selection, gaps show green answers on Toggle gaps (touch branch), tap targets; 1280 layout: two columns |
| `PERSIST` | each localStorage key the page writes (`nightMode`, `TTSOnClick`, `useDictionaryAudio`, `showSettings`, `langCode`, `translLangCode`, `videoWidth`, `speedFactors`, `masterPBR`, `fontSize`, `pickedVoices`, `textActionPrompt`, `textActionUrl`, `ttsSplitBy`) survives a reload and takes effect |
| `HEALTH` | no uncaught page errors and no console errors (beyond the allow-list) on every fixture and on `default.txt`, `live-radio.txt`, `live-tv.txt`, `shadowing.txt` and a sample of snapshot tasks |

The list of IDs is final only after implementation. The implementer walks the page in the browser and adds a case for anything found that is not in this map.

### 3. Fixtures: generated, routed, offline

- **Media:** the script generates a mono 16 kHz WAV in memory (alternating 1 s tone and 1 s silence, 8 s total) and serves it at `/__fx__/tone.wav` through `context.route`. The silence lets the pause extender and the silence detector be exercised. A short video fixture is generated only if a `video/*` path needs one; otherwise the WAV is also served as `audio/*` for the `<video>` element, which plays audio-only sources. *Alternative:* committing media files to the repo. Rejected because they are binaries on a production site, and the rule "no fixture binaries" keeps the repo clean.
- **Tasks:** fixture task texts (`FX-MAIN`: cues, gaps, dropdown, `<))` line, Toggle gaps, `task-title`; `FX-PLAIN`: no `x-vars`; `FX-SECTIONS`: `:section: de` / `:section: en`; `FX-EPISODE` with a routed `dir.info`; `FX-XVARS` for options) live as constants in the script and are quoted in the catalog. They are routed under `/__fx__/`.
- **Route matching uses a predicate on the URL path**, not a glob. During exploration, a glob like `**/__fx__/tone.wav` also matched the page URL `task.html?m=/__fx__/tone.wav` and replaced the page itself.
- **The real `tasklist/*.txt` and `_content/`** are used only for load and health checks, never for exact assertions on content, which can change.

### 4. Isolating third parties and Web Speech

- All requests to hosts other than the local server are aborted by default, except the ones that are stubbed: MyMemory returns a canned translation, and the dictionary audio endpoint returns the WAV. YouTube and Google Translate are blocked. Cases that need them are `manual`.
- `add_init_script` installs a **speech stub** before page scripts run. `speechSynthesis.getVoices()` returns a fixed voice list (en-GB, en-US, de-DE, zh-CN …), `speak()` records `{text, lang, rate, voice}` in `window.__tts`, and `onstart`/`onend` fire asynchronously, so that loops and overlays advance. An optional `SpeechRecognition` stub can be told to emit a transcript, so that STT flows can be checked as `auto`. Real-voice and real-microphone checks stay `manual`.
- `window.open` is not stubbed. The script waits for the popup and asserts its URL, then closes it. Blocked third-party loads in the popup do not matter. Clipboard is checked through `navigator.clipboard.readText()` with clipboard permissions granted. Downloads are checked through `expect_download`. `window.print` is replaced by a counter.

### 5. Runner shape

`python3 .claude/scripts/task-page-regression.py --changed http://localhost:A [--baseline http://localhost:B] [--only TP-CLOZE] [--out <dir>] [--headed]`

- One Chromium, a fresh context per case (clean localStorage), viewport 1280×900 by default. `RESP` cases use 375×812 with `is_mobile` and `has_touch`. Autoplay is allowed with `--autoplay-policy=no-user-gesture-required`.
- A small DSL-free structure: each case is a Python function `def tp_cloze_03(page): ...` registered with `@case('TP-CLOZE-03', priority='P0')`. It uses `expect(...)`-style helpers that raise `AssertionError` with a clear message. No pytest, so nothing to install.
- **The selector map** `SEL = {'editTask': '#edit-task', ...}` sits at the top. A redesign that renames or moves elements updates only this map.
- **Waiting:** event-based waits (`wait_for_function` on player state, element state, `window.__tts` length) with short timeouts (≤5 s per wait) instead of fixed sleeps, and a global case timeout. During exploration, a hidden element made `page.click` hang for the default 30 s. The script sets `page.set_default_timeout(5000)`.
- **Output:** `<out>/results.json` (`id`, `status` ∈ pass/fail/error/skip, `baseline` status, message, duration), `<out>/report.md` (totals, then regressions, new failures, pre-existing failures and skipped cases), and `<out>/shots/<id>-<variant>.png` for the `visual` set (desktop/mobile × day/night of: default page, FX-MAIN, settings open, advanced open, tooltip, TTS overlay, infopage editor). Exit code 0 means no regression, 1 means at least one regression, 2 means a setup error.
- **Classification with `--baseline`:** a case that passes on the baseline and fails on the changed version is a **regression**. One that fails on both is **pre-existing**. One that fails only on the baseline counts as **fixed or changed**: allowed only when the change says so.
- **Flake control:** a failing case is retried once. A pass on retry is reported as `flaky`, which counts as a pass but is listed, so that flaky cases get fixed.

### 6. When the suite must run (instruction wording)

The trigger mirrors the existing "Task rendering changes" rule. Run the suite when the diff touches `task.html`, any file `task.html` loads (`parts/audiodrill-task.js`, `bottom-bar.js`, `tts.js`, `stt.js`, `vocab.js`, `word-ref.js`, `silence-detector.js`, `shared.css`), `tasklist/default.txt`, or the suite itself. If unsure, run it. The verdict can be PASS only when:
1. the full `auto` run on changed + baseline shows **zero regressions**;
2. every `manual` and `visual` case that qa-tester can perform is walked, and the rest are listed as NOT VERIFIED with a reason;
3. intended behaviour changes are matched by updated cases in the same diff.

qa-tester runs the script itself, as it does with `compare-task-renders.py`. It never edits the catalog or the script. If a case is wrong, it reports that, and the caller fixes it.

### 7. Instruction edits

- `CLAUDE.md`: a new subsection "Task page changes: walk every test case" right after "Task rendering changes" (trigger, command, verdict rules, the maintenance rule), a Map row for `docs/TASK_PAGE_TESTS.md`, and a line under "Definition of done" step 3.
- `.claude/agents/qa-tester.md`: a new step between the render comparison and the browser checks: run the suite on both servers, read `report.md`, walk the manual and visual cases, and add a "Task page suite: N auto (X pass, Y regressions, Z pre-existing), M manual walked, K not verified" line to the report format.
- `.claude/skills/verify-in-browser/SKILL.md`: a table row for "task.html or anything it loads".
- `openspec/config.yaml`, `rules.tasks`: "If the change can affect task.html, the final QA task includes a full run of docs/TASK_PAGE_TESTS.md (task-page-regression.py on baseline and changed, plus the manual cases)."

## UI/UX

None. This change adds no visible UI and does not touch site files, so the design skills do not apply.

## Risks / Trade-offs

- [Brittle selectors break on a redesign] → Selectors are centralised in `SEL`. The catalog states behaviour, not selectors. The baseline run still uses the old DOM, so a selector that no longer matches on the changed version shows up as a regression, and the fix is a one-line map update made in the same change.
- [Timing flakiness (media, async scripts `tts.js`/`stt.js`/`word-ref.js` load in no fixed order)] → Event-based waits, one retry with `flaky` reporting, generous but bounded timeouts. Each case first waits for `loadingDone` (`#screen-cover` hidden) and for `tts`/`recognition` globals.
- [Stubs hide real integration bugs (TTS voices, MyMemory, YouTube)] → The stubs check that the page *calls* the integration correctly (text, language, URL). Real integrations are `manual` cases, and qa-tester marks them NOT VERIFIED when it cannot run them.
- [Characterizing a bug locks it in] → Known quirks are labelled in the catalog and in `KNOWN_ISSUES.md`. A later fix updates the case and names it in the proposal. That is the maintenance rule working as intended.
- [Suite run time slows every task.html change] → Target ≤5 min per server. `--only` is for iteration during development, but the final QA run is always the full suite.
- [Catalog and script drift apart] → The script refuses to run (exit 2) if a case ID in the script is missing from the catalog, or if an `auto` case in the catalog has no implementation. A cheap parse of `### TP-…` headings is enough.
- [Coverage gaps: something on the page has no case] → The inventory table, plus a script self-check: it collects every `id` under `body` and every element with an `onclick` at load time, and lists any that are missing from the catalog's inventory. The list is a warning, not a failure, because some ids are internal containers.

## Migration Plan

Nothing to deploy: the change adds docs and a dev script. Rollback means reverting the commit. The first full run at HEAD must be all-pass, apart from documented `skip`/known quirks. That run is the baseline record, and its totals go into the catalog header (date, commit and counts).

## Open Questions

- Should the generated video fixture be added (for `<video>`-specific paths such as the resizer and `video-size`), or is the WAV-in-`<video>` approach enough? This is decided during implementation by whether those cases can assert on it. Either way it is generated, never committed.

## Revision: cost (2026-12-03)

The user replaced the "full walk after every change" rule, to save tokens. After a Task page change qa-tester now runs the scripted pre-check and walks the affected areas and any failing `auto` case. The whole catalog is walked only when the user asks. This supersedes any earlier statement in this file that every case runs on every change. Risk accepted: a break outside the affected areas, in a case the script does not cover, can go unnoticed until the next full walk.
