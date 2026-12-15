# Architecture

Audiodrill (https://audiodrill.com) is a static site for practising listening, speaking and vocabulary in foreign languages. It is plain HTML, CSS and JavaScript. It has no build step, no package.json, no bundler, no framework and no ES modules. Netlify serves the repo root as-is.

Line numbers below were correct on 2026-12-02. They drift as the code changes, so search for the function name if a number no longer matches.

## 1. Pages

| Page | Role |
|---|---|
| `index.html` | Landing page and redirector. An early inline script (`index.html:5-36`) handles the routing: `?shorturl=` is expanded through a Google Apps Script. Some keys (`wlist, w, sl, ml, game, shadow-read, tts-read, dictate, ngram`) go to `/words/`, `?home` stays on the landing page, and **any other query string, or a non-empty `localStorage`, goes to `/task.html`** (`index.html:34`). So a returning visitor almost never sees the landing page, and any new localStorage key changes how `/` behaves. |
| `task.html` | The main "Tasks" app: a media looper (YouTube, HTML audio/video, live streams) with a clickable transcript, cloze gaps, TTS (text-to-speech) reader, shadowing, dictation, vocab and translation. About 6300 lines, with CSS, markup and two large inline scripts. |
| `words/index.html` | Words and phrases explorer (dictionary references, YouGlish, ngrams), voice games, shadow reading, TTS reader, dictation. Entry point: `window.onload` → `analyzeURL()`. |
| `embed.html` | Voice game for iframes (`/embed?game=1&url=…`). |
| `demo-embed.html` | Public "Embed in your site" demo page. Uses `tasklist/demo1.txt` and `tasklist/demo2.txt`. |
| `info/index.html` | Info viewer. `?show=<name>` loads `info/<name>` or `info/<name>.txt`. `feedback` shows a Google Form, and `help` and `contribute` are built in. |
| `404.html` | Client-side router for "pretty" paths: `/t/…`, `/m/…`, `/txt/…`, `/l/…` → `task.html?<type>=…`. A pasted YouTube or Google Docs URL after the domain also works. Netlify serves this page for unknown paths. |
| `go/tv.html` | Redirect stub to `/?t=/tasklist/live-tv.txt`. It duplicates the `/tv` rule in `_redirects`. |
| `embed-demo.html` | An older embed demo that nothing links to. Legacy. |

### `_redirects` (Netlify)
Short links: `/tv`, `/radio`, `/rbbc`, `/rpl`, `/irrverbs`, `/news`, `/contact` and others. `/u/*` → `/?u=:splat` (Firebase directory lookup), `/w/:slug` → `/words/?w=`, `/g/*` → `/words/?game=1&url=//:splat`. Some rules point to external Google Forms, Docs and Sheets and to `text-gapper.netlify.app`. Rules such as `/voa1*` place a splat in the middle of a path segment. Check what Netlify actually does with them before you change anything nearby. Netlify also serves `/embed` for `embed.html` (pretty URLs).

## 2. Script loading

All JS is classic `<script>` tags sharing one global scope. The only `type="module"` block (`task.html:1059`) is fully commented out.

**task.html** (`task.html:957`, `:1051-1057`):
`parts/shared.css` → `audiodrill-task.js` → `bottom-bar.js` → `tts.js` *(async)* → `stt.js` *(async)* → `vocab.js` → `word-ref.js` *(async)* → Google Translate `element.js` → inline script `:1068-2495` → inline script `:2800-6257`.
`parts/silence-detector.js` is loaded at runtime as an AudioWorklet (`task.html:~5997`). The YouTube IFrame API is injected by `loadYTAPI()`.
`tts.js`, `stt.js` and `word-ref.js` are `async`, so they run in no fixed order. Never call into them at parse time.

**words/index.html** (`:611-631`, `:806-809`, `:2573-2574`):
`shared.css` → an inline stub that defines `var widget` and `setPlayerSpeed` *before* `audiodrill-task.js` → `audiodrill-task.js` → `grammar-game.js` → `howto-info.js` → `read-game.js` → `var-grammar-game.js` → `vocab.js` → `color-game.js` *(defer)* → `math-game.js` *(defer)* → Google Translate → page markup → `word-ref.js` → `tts.js` → `stt.js` → `bottom-bar.js` → inline script `:811-2571` → `youglish-widget.js` *(async)* → YouGlish widget *(async)*.

**embed.html**: `shared.css` → `audiodrill-task.js` → `grammar-game.js` → `tts.js` → `stt.js` → inline script.
**info/index.html**: `shared.css` → Google Translate → `audiodrill-task.js` → `bottom-bar.js`.
**demo-embed.html**: `shared.css` → `audiodrill-task.js` → `bottom-bar.js` → Google Translate.
**404.html**: only `../parts/shared.css`.
**index.html**: no `parts/`; inline CSS and Google Translate only.

**A change to a file in `parts/` affects every page that loads it.** List those pages in the proposal and verify each of them.

## 3. Shared code (`parts/`)

| File | Provides |
|---|---|
| `audiodrill-task.js` (~3200 lines) | The core library. Global state `players`, `gstore` (`:1`). DOM helpers `elid`, `qsel`, `setElHTML`, `getUrlKey`, `urlHasKey` (`:7-32`). Loading: `loadElementFromURL` (`:143`), `loadElementWithText` (`:212`), `parseTaskText` (`:366`). URL mapping: `getNewURL` / `adjustUrl` (`~:689-708`) map `//x` to `https://drmedia.netlify.app/x` and `s2://` or `/2/` to `raw.githubusercontent.com/xlcalc/blog/main/`. Also `displayInfopage`, `gstore.tips`, `audioRecorder`, `speedCtrl`, `highlightText` (`:1849`), `fetchText` / `ioRequest` (`:2179-2198`), `fetchDirInfo` (`:2200`), episode navigation, `loadCommonItems`, `setVoiceList`, `detectLang` (`:2726`), MyMemory translations (`gstore.fetchTranslation`), `getYouTubeId`, `gstore.textAction` (Ask-AI URL template). |
| `shared.css` | CSS variables, night mode, utility classes, shared components. Linked *after* each page's inline `<style>`. |
| `bottom-bar.js` | `uiblox`: top menu, bottom bar and footer HTML (with embedded CSS), share and chevron icons. |
| `tts.js` | Web Speech synthesis wrapper (`tts`); reports events through `ttsCallBack(cmd, data)`. |
| `stt.js` | Web Speech recognition (`recognition`, `mic`); calls the page's `handleSttResult` and `sttCallback`. |
| `vocab.js` | `gstore.vocab`: the user vocabulary. |
| `word-ref.js` | `wrstore`: dictionary and reference lookups. |
| `grammar-game.js` | Voice games (`ttsGame`, `drillText`, `dlg`), `parseGrammarGame` (`:77`). |
| `read-game.js`, `var-grammar-game.js`, `color-game.js`, `math-game.js`, `howto-info.js` | Words-page games and how-to content. |
| `youglish-widget.js` | `youglish`: the YouGlish embed. |
| `silence-detector.js` | AudioWorkletProcessor `SilenceDetector`, used by `PauseExtender` in `task.html`. |

### Page flags
`gstore.isTasksPage` (`task.html:1070`), `gstore.isWordsPage` (`words/index.html:1663`) and `gstore.isEmbedPage` (`embed.html:173`). Shared code branches on them through `tasksPageActive()` and `wordsPageActive()`.

### Callback contract (page ↔ parts)
Shared parts call global functions that **each page must define**. This works because the calls happen late, at runtime.

- `audiodrill-task.js` → `gCallback(cmd, par)`, `ttsCueClick`, `handleKeyEvent`, `shiftCapsCallback`, `setPlayerSpeed`, `cueTagBtn`, `getActivityKey`, `loadVoiceList`, `refreshTask`
- `stt.js` → `handleSttResult`, `sttCallback`
- `vocab.js` → `vocabCallback`, `showTopSettings`
- `word-ref.js` → `wrCallback`
- `youglish-widget.js` → `ygCallback`

`task.html` and `words/index.html` each have their own version of `gCallback`, `vocabCallback`, `handleSttResult`, `loadVoiceList` and others. Pages that don't need a feature define a stub, e.g. `const displayInfo = () => null;` in `embed.html`. When you add a new callback, define it on every page that loads the calling part. Messages are SCREAMING_SNAKE strings, e.g. `gCallback('DIR_INFO_LOADED')` and `ttsCallBack('TTS_STARTED')`.

## 4. task.html section map

| Lines | Section |
|---|---|
| `17-31` | Night mode applied before first paint (`?nightmode`, `localStorage.nightMode`) |
| `33-955` | Page CSS |
| `961-1048` | Markup: whiteboard, chunk tooltip, vocab modal, top menu and settings, player box |
| `1068-1125` | Globals `StartFrom`, `StopAt`, `player`, `htmlPlayer`, `tstore`; HTML player events |
| `1126-1378` | Cloze (gaps and dropdowns): `prepareCloze`, `makeTestForm` (`:1140`), `checkGapMatch`, `viewTestAnswers` |
| `1381-1580` | Media loading: `setPlayer`, `loadYTVideoByID`, `getVideoByURL`, `showPlayerBox` |
| `1581-1946` | YouTube player: `loadYTAPI`, `onYouTubeIframeAPIReady`, state handlers, `replayFragment`, `replayFragmentCore` |
| `1947-2139` | "The Great Loop" and "The Great TTS Loop": cue playback |
| `2140-2226` | Recording: `handleRecording`, `playRecording`, `playCue` |
| `2227-2420` | URL routing and task loading: `analyzeURLParams` (`:2227`), `loadTaskByDir`, `getUrlFromDirFile` (Firebase, then a Google Doc directory), `loadTaskFromURLParam`, `loadHtmlTaskByURL` |
| `2422` | `gCallback`; then `episodeBar` |
| `2495-2797` | More markup: settings, loop controls, task box, episode navigation, dictation, TTS reader, footer |
| `2813-2875` | Word list. Unused since H2 2025, per `task-notes.md` |
| `2890` | `class ToggleSwitch` (persists to localStorage) |
| `2981` | **`window.onload`, the entry point**: `loadSTT`, `loadCommonItems`, `analyzeURLParams`, `setNightMode`, `pausesAV.init` |
| `3036-3150` | Settings panel |
| `3151` | `handleKeyEvent` (hotkeys) |
| `3233-3381` | Video sizing and the column divider (`tstore.colSplit`, `setVideoSize`) |
| `3395-3560` | Task media: `processTaskMedia`, `processTimeStamps`, `cueTagBtn` |
| `3562-3660` | Episodes, history, `movePlayer`, `prepXAudio` |
| `3661` | `analyzeXvars` (`<x-vars>` options) |
| `3826-4068` | `tstore.translation` (paired translation sections, experimental, 2026-02) |
| `4069-4240` | `taskTextHandler`, `handlePairedLines`, `vocabCallback`, `afterTaskLoaded` |
| `4241-4450` | Text selection and interaction |
| `4453-4884` | `tstore.ttsOverlay` (TTS sentence reader, shadowing) |
| `4885-5070` | Clicked-word handling, `tryDictAudio`, `tstore.showChunkTooltip` |
| `5071-5196` | Vocab UI, `downloadTask` |
| `5198-5343` | `translLangCtrl`, `tstore.transl` (cache → task vocab → MyMemory) |
| `5372` | `setNightMode` |
| `5385` | `tstore.sentences` (sentence splitting) |
| `5521-5695` | `tstore.STT`, voice input, special keys |
| `5696-5830` | `printTask`, `gstore.goodJob`, `stopWatch`, `gstore.taskParts` (`:section:` languages) |
| `5832-5943` | How-to, tips, `makeTaskFromUserText`, `tstore.loadTaskFromText` |
| `5954-6216` | `class PauseExtender`: uses the silence-detector worklet to extend pauses and replay audio/video. `prepReplay` is at `:6174`. Also reloads `.m3u8` streams. |
| `6219` | `tstore.pausesAV` |

## 5. URL parameters

- **task.html**:
  - `t` / `tasklist`: task URL; `gdoc:` prefix allowed; `//x` means drmedia.
  - `u`: Firebase directory key.
  - `l`: encoded task.
  - `txt`: plain text, where `-` means a space and `~~` a newline.
  - `m`: media URL.
  - Playback: `s`, `e` (start and end), `c` (max cues), `r` (repeats; `0` means infinite), `speed`, `pause`.
  - Options: `record`, `stt`, `lang`, `tlang`, `section`, `video-size`, `nightmode`, `from-words`, `stream`.
- **words/**: `game`+`url`, `shadow-read`, `tts-read`, `dictate`, `w`, `wlist`, `ngram`, `sl`, `ml`, `lang`, `speed`, `split`, `font-size`, `pubchem`, `noauto`, `voice`. `read-game.js` also reads `read`, `read-enc`, `notes-enc` and `user-leads`.
- **embed**: `game`, `url`, `lang`, `debug`.
- **index**: `shorturl`, `home`.
- **info**: `show`.

## 6. localStorage keys

`nightMode`, `TTSOnClick`, `useDictionaryAudio`, `showSettings`, `langCode`, `translLangCode`, `sectionTLang`, `videoWidth`, `splitWidth` (player width set with the column divider; absent until the learner moves it), `splitHintSeen` (set once the divider's hint nudge has played or the divider was used), `speedFactors`, `masterPBR`, `fontSize`, `pickedVoices`, `textActionPrompt`, `textActionUrl`, `autoStartVideo`, `ttsSplitBy`. Keys are camelCase.
`showSettings` is `1` (the learner left the settings panel open), `0` (the learner closed it) or absent (never chosen). Only `1` opens the panel on load; `show-settings` in x-vars does not.
Remember `index.html:34`: once any key exists, `/` redirects to the Tasks page.

## 7. Where content lives

Most task content is **not in this repo**:
- `//path` → `https://drmedia.netlify.app/path` (the main content site)
- `s2://` or `/2/` → `raw.githubusercontent.com/xlcalc/blog/main/`
- Firebase Realtime DB `audr-frb-default-rtdb` (`/dir/<key>.json`): user directory lookup, read without auth
- Google Docs export: a directory doc, and tasks via `gdoc:`
- Dropbox and arbitrary URLs

In-repo content: `tasklist/*.txt` (built-in tasks: the default start page, live TV and radio, demos, shadowing), `info/*.txt` (info pages), `game/*.txt` (voice games). See `docs/CONTENT_FORMATS.md`.

## 8. External services

| Area | Services |
|---|---|
| Media | YouTube IFrame API, YouGlish widget, HTML5 audio/video incl. HLS radio and TV streams |
| Speech | Web Speech API (TTS and STT), MediaRecorder, AudioWorklet, Oxford dictionary mp3 audio |
| Translation | MyMemory API; outbound links to Google Translate, Bing and DeepL; Google Translate page widget on most pages |
| References (`word-ref.js`) | dictionaryapi.dev, Datamuse, Wiktionary, Openverse, PubChem, playphrase.me, Google Ngrams |
| Other | Google Apps Script (short links), Firebase RTDB, Google Forms (feedback), a `chatgpt.com/?q=` link template |
| Analytics | none |

## 9. Repo housekeeping files

- `README.md`: product pitch.
- `task-notes.md`: the owner's TODOs, ideas and known issues.
- `changes.txt`: the old changelog for 2020-2023, no longer kept. Git history now serves that purpose.
- `docs/KNOWN_ISSUES.md`: bugs, risks and dead files found during the 2026-12 handover.
- `test/`: manual scratch pages, not an automated test suite.
- `docs/TASK_PAGE_TESTS.md`: the test cases for the Task page, which qa-tester uses after every Task page change (pre-check and affected areas; the whole catalog on request). `.claude/scripts/task-page-regression.py` runs the scripted (`auto`) part of them and provides the fixtures and stubs for the rest.
