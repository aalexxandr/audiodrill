# Task page test cases

This is the regression contract for the Task page (`task.html` and everything it loads). It describes how every feature, control and hotkey behaves at commit `8f22cc5` (2026-12-03). The cases were found by using the page in a real browser.

**Who runs it:** the **`qa-tester` agent**. It walks these cases itself in a browser and reports PASS or FAIL. A human can follow the same steps.

**When:** at the end of every change that can affect the Task page. That is any change to:
- `task.html`;
- a file that `task.html` loads: `parts/audiodrill-task.js`, `parts/bottom-bar.js`, `parts/tts.js`, `parts/stt.js`, `parts/vocab.js`, `parts/word-ref.js`, `parts/silence-detector.js`, `parts/shared.css`;
- `tasklist/default.txt`, `tasklist/live-radio.txt` or `tasklist/live-tv.txt`;
- this file or `.claude/scripts/task-page-regression.py`.

**How much:** only what the change can reach (CLAUDE.md, "How much to test"). A change of looks only needs no catalog case. A change of behaviour needs the script for the affected areas (`--only`), the named cases and the failing `auto` cases. The **whole catalog** is walked only when the user asks for it, for example after a large redesign stage. The steps below describe the tools; they don't widen this scope. The trade-off: a break far from the change can go unnoticed until the next full walk.

## 1. How the tester runs the catalog

### 1.1 Two servers

From the repo root:

```sh
python3 -m http.server 8101                                  # changed: the working tree (background)
git worktree add --detach <scratchpad>/base HEAD
ln -s "$PWD/_content" <scratchpad>/base/_content             # only if _content/ exists
(cd <scratchpad>/base && python3 -m http.server 8102)        # baseline: unchanged HEAD (background)
```

Never use `git stash` or `checkout`. At the end, stop both servers and run `git worktree remove --force <scratchpad>/base`.

### 1.2 Step 1: the fast pre-check (`auto` cases)

The `auto` cases are also scripted. Run the script first: it checks them on both servers in a few minutes and points at problems.

```sh
python3 -B .claude/scripts/task-page-regression.py --changed http://localhost:8101 \
    --baseline http://localhost:8102 --out <scratchpad>/tp
```

The full run takes about 10 minutes with `--baseline`, which is longer than a foreground command may run: start it in the background and wait for it to finish. A case that fails only with a page load timeout (`Page.goto: Timeout`) is usually load on the machine: rerun it with `--only <ID>` before calling it a regression.

Read `<scratchpad>/tp/report.md`. Then, for each failing `auto` case, open it in the browser and walk its steps from this catalog by hand:
- If the behaviour is really broken, report it as a bug, with your own steps and evidence.
- If the page works and only the script's selector is stale (the redesign moved or renamed a control), it is not a bug. Report "script selector stale: `SEL['<key>']`" so the caller can update the selector map. The case counts as passed only after you have walked it by hand.

Also walk by hand **every `auto` case in the area that the change touched**, even when the script passes it: the script cannot see that something looks wrong.

### 1.3 Step 2: walk the `agent`, `device` and `visual` cases

Walk every case of the affected areas in a real browser (in a full walk: every `agent`, `device` and `visual` case of the catalog). Do it on the changed server, and on the baseline whenever a result differs from the expected one.

Use Python Playwright (see `.claude/skills/webapp-testing/SKILL.md`) with the session helper from the script. It gives you the fixtures, the Web Speech stubs and the network routing that the cases expect:

```python
import importlib.util, sys
sys.dont_write_bytecode = True
from playwright.sync_api import sync_playwright
spec = importlib.util.spec_from_file_location('tp', '.claude/scripts/task-page-regression.py')
tp = importlib.util.module_from_spec(spec); spec.loader.exec_module(tp)

with sync_playwright() as pw:
  b = pw.chromium.launch(args=tp.CHROMIUM_ARGS)
  t = tp.session(b, 'http://localhost:8101')                # desktop 1280×900
  # t = tp.session(b, base, mobile=True)                    # 375×812, touch
  # t = tp.session(b, base, stt=False)                      # a browser without speech recognition
  t.task('main.txt')                                        # = /task.html?t=/__fx__/main.txt
  t.click('cue')                                            # keys of tp.SEL, or any CSS selector
  print(t.player(), t.tts(), t.overlay_text(), t.errors)
  t.page.screenshot(path='<scratchpad>/x.png')
```

The helper (`T` in the script) has:
- `go(path)`, `task(name, extra)` and `reload()`, which wait until the page is ready;
- `click`, `js_click`, `fill`, `press` and `select_text(word)`; `click_word(word, modifiers)` clicks one word;
- `open_settings()` and `open_advanced()`;
- `shown`, `value`, `text`, `classes` and `ls(key)` (localStorage);
- `player()`, which returns `{t, paused, rate, src, muted, looper}`;
- `tts()`, the list of utterances the page spoke, and `tts_clear()`;
- `clipboard()`, `overlay_text()`, the text of the page's message overlay, and `popup(action)`, the URL a click opened in a new tab;
- `errors`, page errors and console errors outside the allowed noise; `external`, the third-party requests made.

`t.page` is the raw Playwright page. Anything else is plain Playwright.

What the stubs do:
- `speechSynthesis` speaks nothing. It records each utterance in `window.__tts` (`text`, `lang`, `rate`, `voice`) and fires `end` after `window.__ttsDur` ms (120 by default). The voices are `Fake en-GB`, `Fake en-US`, `Fake de-DE`, `Fake fr-FR`, `Fake es-ES`, `Fake it-IT`, `Fake pl-PL`, `Fake ru-RU`, `Fake cs-CZ` and `Fake zh-CN`.
- `SpeechRecognition` is a fake. `window.__sttSay('text')` delivers a recognised phrase while recognition is running and returns `false` when it is not.
- `window.print` only counts its calls in `window.__printed`.
- MyMemory always answers `FX-TRANSLATION` (quality 74). Oxford dictionary audio is served the fixture WAV. Wikipedia and Wiktionary answer 404. A new tab gets an empty page, so you can still read its URL. Every other third-party request is blocked.

Cases of type `device` need what the stubs replace: a real microphone, real voices, YouTube or live streams. For those, run a second session without stubs and with the network: plain Playwright (installed Chrome, `channel='chrome'`, works better for YouTube), or the gstack `browse` CLI on `http://localhost:8101/task.html?…`. Anything that still cannot be checked headless is reported as **NOT VERIFIED (reason)**, never as passed.

### 1.4 Verdict

- **FAIL** if any case shows a **regression**: it behaves as expected on the baseline and differently on the changed version. The same applies to a new page or console error, and to a task that stops loading.
- A difference that the change **intends** is allowed only if the change lists the case IDs it alters. The change must also update those cases in this file in the same change.
- A case that fails on the baseline too is **pre-existing**: it does not block, and it is listed for `docs/KNOWN_ISSUES.md`.
- In the report, name the areas walked and not walked, and give the totals: `auto` (script pass/fail, walked by hand), `agent`, `device` (verified / NOT VERIFIED) and `visual`, plus every regression with its case ID.

### 1.5 Maintenance

- A change that alters Task-page behaviour on purpose updates the affected cases here (steps and expected results) and names them in its proposal.
- A redesign that only moves or restyles controls changes no expected result. It updates the selector map `SEL` in the script.
- A new control or feature gets new cases and an Inventory row in the same change.
- Never renumber IDs. A removed feature keeps its ID, marked *removed*.

## 2. Case format

```
### TP-<AREA>-NN · <title> [P0|P1|P2 · auto|agent|device|visual]
Fixture / URL · Steps · Expected
```

- **Priority:** P0 means the learner's core loop (load, play, repeat, check, hear) is broken. P1 is a visible feature. P2 is an edge case or a known quirk.
- **Type:**
  - `auto`: also checked by the script; walk it by hand when it fails or when its area changed.
  - `agent`: the tester walks it in the browser with the session helper.
  - `device`: needs real hardware or network (microphone, voices, YouTube, streams).
  - `visual`: compare screenshots of the baseline and the changed version.
- **Expected** values are exact. Text is quoted as the page shows it. `≈` means "within the stated tolerance".
- *Known quirk Qn* marks today's behaviour that is probably a bug. The case asserts it as it is, so that a fix shows up as an intended change. See §6.
- Unless a case says otherwise: desktop 1280×900, day mode, fresh browser context (empty localStorage), with the stubs.

## 3. Fixtures

The fixtures are served by the session helper at `/__fx__/<name>` (for example `/task.html?t=/__fx__/main.txt`). They are not files in the repo: their text is in `FX` in the script and is quoted here. `tone.wav` (any `/__fx__/*.wav` name) is generated: 8 s, 16 kHz mono, a 440 Hz tone during seconds 0–1, 2–3, 4–5 and 6–7, silence in between.

**FX-MAIN** · `/__fx__/main.txt`

```
<x-vars audio=/__fx__/tone.wav task-title="Fixture header">
### Fixture task
:lang:en
1. 0:00-0:01 The cat sat on the mat.
2. 0:02-0:03 Dogs like to <<run => r__>> fast.
3. 0:04-0:05 Birds can fly high.
4. <))The weather is nice today.
Pick: [[is|**are|am]] they here?
Colour: [[blue/azure]]
Name: <<Anna>>
{x-view-gaps}
```

**FX-PLAIN** · `/__fx__/plain.txt`

```
### Plain task
<))Good morning, how are you?
<))I am fine, thank you.
```

**FX-SECTIONS** · `/__fx__/sections.txt`

```
:section: de
<))Guten Morgen. Wie geht es dir?

:section: en
<))Good morning. How are you?
```

**FX-XVARS** · `/__fx__/xvars.txt`

```
<x-vars task-title="Options task" task-icons=off doc-title="Options doc" r=3 speed="1, 0.8, 0.6" lang=de>
<))Das ist ein Test.
```

**FX-EPISODE** · `/__fx__/ep/dir.info`

```
index-file: ep-index.txt
doc-title: Fixture series
first-episode: 1
last-episode: 3
x-vars: show-settings
txt1: Folder text one
```

**FX-EPISODE** · `/__fx__/ep/ep01.txt`

```
### Episode one
{txt1}
<))First episode line.
```

**FX-EPISODE** · `/__fx__/ep/ep02.txt`

```
### Episode two
{txt1}
<))Second episode line.
```

**FX-EPISODE** · `/__fx__/ep/ep03.txt`

```
### Episode three
{txt1}
<))Third episode line.
```

**FX-EPISODE** · `/__fx__/ep/ep-index.txt`

```
### Fixture series index
[Episode one](/?t=/__fx__/ep/ep01.txt)
```

**FX-VOCAB** · `/__fx__/vocab.txt`

```
:lang:en
<))The weather is nice today.
<))We walk in the park.

:vocab:
weather = pogoda
park
```

**FX-CLOZE-TEXT** · `/__fx__/textcloze.txt`

```
<x-vars text-cloze>
Fill in: <<apple>> and <<pear => p__>>.
{x-view-gaps}
```

MyMemory stub reply: `FX-TRANSLATION` (quality 74) and `FX-LOW` (quality 10).

Repo tasks used as they are: `tasklist/default.txt` (the start page), `tasklist/live-radio.txt`, `tasklist/live-tv.txt`, `tasklist/shadowing.txt`, `info/task-markup.txt`; when it exists, the snapshot task `_content/en/a2/eaw/eaw01.txt`.

## 4. Inventory: every control and who covers it

Every control of the page is listed with the cases that cover it. Add a row when a control is added. The script's `--inventory` option lists the ids on the page that are missing here.

| Area | Control (id or selector) | Covered by |
|---|---|---|
| Loading | `#screen-cover`, `#transcriptText`, `.spinner`, `document.title` | LOAD-01..11, HEALTH-01..03 |
| URL | `?t ?l ?txt ?m ?s ?e ?c ?r ?speed ?pause ?lang ?tlang ?record ?stt ?nightmode ?video-size ?from-words ?section` | LOAD-04..06, URL-01..10, TRANS-06, THEME-03 |
| Start page | `#story`, `#media-url`, `#go-btn`, sample buttons, `.chevron-btn` blocks, `input[type=url]` + Go, `#open-media2`, `span.task-tip[ref]` arrows, links | START-01..07 |
| Header | `#task-header`, `#task-title`, `#task-icons`, `#new-task`, `#open-task`, `#edit-task`, `#print-task`, `#download-task`, `#share-link`, `#tts-lines-btn` | HDR-01..12, TTS-01 |
| Editor (infopage) | `#infopage`, `#infopage-content`, `#infopage-close`, `#infopage-save-yes`, `#infopage-save-no`, `#media-url-input2` | HDR-02..05, HDR-08, HDR-12, ADV-04, MENU-03 |
| Drag and drop | `.dropzone` | DND-01..02 |
| Player | `#left-column`, `#html-audio`/`#html-video`, YouTube iframe, `#player-title`, `#col-splitter` | MEDIA-01..12, SET-13, SET-16, SET-17, SET-18, SET-19, PERSIST-04, STREAM-01..04, RESP-02, RESP-03 |
| Cues | `#transcriptText button.cue`, `a.cue[url]` | MEDIA-01..12, STREAM-01..04 |
| Numbered playable lines | `.task-line` | VISUAL-04, MEDIA-01 |
| Settings panel | `#settings-sign`, `#playerManualControls`, `#playerManualControlsTag`, `x-vars: show-settings` vs the learner's close | SET-01..02, SET-15, PERSIST-01 |
| Loop | `#ReplayFrom`, `#ReplayTo`, `|||` knobs, `#playstop-button`, `[onclick="copyStartStop()"]`, share fragment, `#rep-num`, `#speed-set`, `#max-cues` | ADV-02..05, ADV-14, MEDIA-03, MEDIA-05, MEDIA-10, URL-01..04 |
| Advanced | title + chevron, `#time-shift`, `#hop-back`, `#hop-forward`, `.time-mark-btn`, `#loop-threshold`, `#longLoopCheckbox`, `#min-silence`, pause slider + label, `#pause-box`, `#mute-checkbox`, `#post-rec-set`, media URL + 🔍, `#open-media` | ADV-01..14 |
| Speech settings | `#rec-switch`, `#setpbr`, `#language-select`, `#voice-select`, voice test 🔉, `#tts-click-switch`, `#use-dic-switch`, `#tr-language-select`, `#ai-prompt-div`, `#ai-url-div`, `#voice-test` | SET-02..09, TRANS-04, PERSIST-01..05 |
| Top settings | `#top-controls`, `#top-controls-label`, its ×, `#font-size-box` / `#input-fsize-set`, `#vocab-settings-box` / `#vocab-mode` | SET-10..12, VOCAB-01, KEY-02 |
| Word actions | word click, ⌘/Ctrl+click, `#chunk-tooltip-menu`, `#speak-btn`, `#ask-ai-btn`, `#search-btn`, `#translate-btn`, `#add-to-vocab-btn`, `.tts-speak-task` | WORD-01..12, TRANS-01..03, VOCAB-03 |
| Translation | `#tr-result`, `#tr-links`, the tip's language select, `:section:` `#orig-lang-ctrl`, `#transl-swap-btn`, `#target-lang-ctrl` | TRANS-01..07 |
| Vocabulary | `:vocab:` marks, look-up page, `#vocab-meaning-input` | VOCAB-01..04 |
| Cloze | `input.cloze`, `select.dropdown`, `label.switch[title="Toggle gaps"]`, `span[data-cloze]` | CLOZE-01..10, STT-01..03 |
| Line reader | `#tts-overlay-controls`, `#ttsPlayMode`, `#play-prev-sentence`, `#tts-play-pause-btn`, `#play-next-sentence`, the reader's speed slider, `#tts-translate-btn`, close ×, `#dictation-box`, `#dictationDiv` | TTS-01..14 |
| Voice input | `#gap-tools-box`, `#spec-keys`, `#langSelectClone`, `#stt-switch` | STT-01..05 |
| Recording | `#rec-switch`, post-recording actions | REC-01..03 |
| Episodes | `#episode-nav` (after the task), `#episode-nav-side` (under the video, desktop), `a.epi-link` / `span.epi-link.discolor`, `.epi-counter`, `episodeLinkClick` | EPI-01..05 |
| Menus | `#topMenuBtn`, `#top-menu` links, `#menuCloseBtn`, `#top-menu-read-lines`, `#top-menu-settings`, `#bottomMenu` links, Google Translate select | MENU-01..08 |
| Theme | `#night-mode-switch`, `[data-themeable]` | THEME-01..04 |
| Message overlay | `.overlay` (`displayMessage`, `displayAlarmMessage`) | many cases; MEDIA-02, HDR-09 |
| Hotkeys | Escape, Shift+F11, Ctrl+`,`, Ctrl+`.`, Shift+←/→, left Ctrl (hold), right Ctrl/⌘, Ctrl/⌘+Shift+E, Enter in `#vocab-meaning-input` | KEY-01..08 |
| Layout | 1280 two columns, 375 stacked, no horizontal scroll | RESP-01..07, VISUAL-01..03 |
| Practice tips | `#practiceTips`, its `clickChevron(this, 'X-P')` blocks, "player" (`tstore.ttsOverlay.init()`), "shadowing" (`tstore.ttsOverlay.shadowLines()`), `#setpbr2`, `#current-pbr2`, `#voice-ctrl-box-intask`, `#voice-select-intask`, `#voice-select-prompt-intask`, `#voice-test-intask`, "More settings" (`showTopSettings()`) | LOAD-10, TIPS-01..04 |
| In-task audio bar | `#x-audio-box`, `closeXaudio()`, HOP / SPEED in the bar | STREAM-03 |
| Start page extras | sample buttons (`elid('media-url').value=…`), "this guide" (`openTaskByUrl('/info/task-markup.txt')`), `#createTasks`, `getVideoFromURLInput` | START-04, START-06, START-09 |
| Generated task controls | `cueButtonClick`, `ttsCueClick`, `checkDropDownList`, `copyTime` (📄 next to From/To), `markTime` (🕑), `toggleRecSwitch` (the recording switch), `hideSettings` (the tag on the open panel), `displayInfopage('help')`, `displayInfopage('contribute')`, `hideTopMenu('HELP')`, `#share-fragment`, `#setpbr-tts-overlay`, `#current-pbr-tts-overlay`, `#play-tts-settings` (only when the settings sit at the top), `#tts-play-btn`, `#tts-pause-btn`, `#tts-select`, `#vocab-mode-show` | MEDIA-01, WORD-03, CLOZE-05, ADV-03, ADV-07, SET-08, SET-01, MENU-03, MENU-06, ADV-05, TTS-14, TTS-03, SET-04, VOCAB-02 |
| Containers with no behaviour of their own | `#advanced-speed-box`, `#basic-controls`, `#bottom-bar`, `#current-pause`, `#current-pbr`, `#font-size-tickmarks`, `#footer-attribution`, `#infopage-save-box`, `#input-fsize`, `#lang-ctrl`, `#lang-voice-box`, `#loop-advanced`, `#loop-advanced-box`, `#loop-advanced-title`, `#loop-chevron`, `#manual-controls-box`, `#master-pbr-box`, `#max-cues-box`, `#media-url-input`, `#media-url-input-box`, `#media-url-label`, `#night-mode-switch-box`, `#page-header`, `#page-row`, `#pbr-box`, `#pbr-tickmarks`, `#player-box`, `#player-box-bgr`, `#player-box-loading`, `#player-with-settings`, `#rec-switch-box`, `#rep-num-box`, `#rightColumn`, `#set-fsize`, `#setpause`, `#setpbr2`, `#settings-box`, `#settings-spacer`, `#show-fsize`, `#show-fsize-set`, `#speed-set-box`, `#taskBox`, `#text-action-box`, `#thresholdForLooping`, `#top-settings`, `#topMenu`, `#transl-lang-box`, `#tts-click-switch-box`, `#tts-sentence-reader`, `#use-dic-switch-box`, `#vocab-tickmarks`, `#voice-ctrl-box`, `#voice-select-prompt`, `#yt-player`, `#yt-video` | covered through the controls inside them; RESP and VISUAL cases |
| Not covered on purpose | `#wb-window`, `#wb-titlebar`, `#wb-close`, `#wb-name-btn`, `#wb-content` (a pad window: no code opens it); `#loop-chevron-old-tbd`, `#loop-chevron-old-tbd2` (old, unused) | — |

## 5. Cases

### LOAD: loading a task

### TP-LOAD-01 · FX-MAIN renders completely [P0 · auto]
Open `t.task('main.txt')`.
Expected: the heading is "Fixture task". There are 3 cue buttons (`button.cue`) with `time` = `0:00-0:01`, `0:02-0:03` and `0:04-0:05`, 3 gaps (`input.cloze`), 1 dropdown (`select.dropdown`) and 1 TTS line button (`.tts-speak-task`). The header shows the title "Fixture header". The left column with the player is visible, its `src` ends in `/__fx__/tone.wav` and it is paused (no autoplay). The loading cover `#screen-cover` is gone.

### TP-LOAD-02 · A task without x-vars [P1 · auto]
Open `plain.txt`.
Expected: the header is shown with the default title "Click on words to hear". The left column is hidden (no media). The text is exactly "Plain task / Good morning, how are you? / I am fine, thank you." (3 lines). `document.title` is "Play video fragments to boost listening and pronunciation skills".

### TP-LOAD-03 · x-vars options [P1 · auto]
Open `xvars.txt`.
Expected: the title is "Options task". The header icons are hidden (`task-icons=off`). `document.title` is "Options doc". `#rep-num` = `3`, `#speed-set` = `1, 0.8, 0.6`, and the speech language select is `de`.

### TP-LOAD-04 · `?l=` base64 task [P1 · auto]
Open `/task.html?l=<base64 of "### Encoded task\n<))Hello from base64.">` (URL-encoded).
Expected: the text is "Encoded task / Hello from base64." with one TTS button.

### TP-LOAD-05 · `?txt=` quick text [P1 · auto]
Open `/task.html?txt=de/Guten-Tag~~Wie-geht--es`.
Expected: the text is "Guten Tag / Wie geht-es": `-` becomes a space, `--` a hyphen and `~~` a new line. Each line has its own TTS button (2). The language is `de`, and localStorage `langCode` = `de`.

### TP-LOAD-06 · `?m=` media only [P0 · auto]
Open `/task.html?m=/__fx__/tone.wav`.
Expected: the player is visible, its `src` ends in `/__fx__/tone.wav` and it is paused. The task text is empty. The title is "Click on words to hear".

### TP-LOAD-07 · Missing task (404) [P2 · auto]
Open `/task.html?t=/__fx__/missing.txt` and wait 2.5 s.
Expected: the cover is gone. The task area still shows its `.spinner`, and no message is shown. *Known quirk Q1.*

### TP-LOAD-08 · No parameters: the start page [P0 · auto]
Open `/task.html`.
Expected: the heading is "Turn a text into language practice". The text area `#story`, the media field `#media-url` and the "Start practicing" button `#go-btn` are visible. The task header is hidden.

### TP-LOAD-09 · Task URL mapping [P1 · auto]
Open `/task.html?t=//en/none.txt`, then `/task.html?t=/2/none.txt` (the network is blocked).
Expected requests: `https://drmedia.netlify.app/en/none.txt` and the folder probe `https://drmedia.netlify.app/en/dir.info`; then `https://raw.githubusercontent.com/xlcalc/blog/main/none.txt`.

### TP-LOAD-10 · Practice tips [P1 · auto]
Open `main.txt`.
Expected: the block `#practiceTips` is shown, collapsed, with the text "Practice tips". On `/task.html?t=/tasklist/default.txt` there are no practice tips.

### TP-LOAD-11 · A real task from the content snapshot [P1 · auto]
Only when `_content/` exists; otherwise report it as SKIPPED (no snapshot). Open `/task.html?t=/_content/en/a2/eaw/eaw01.txt` (served from the repo, no fixture).
Expected: the text contains "Episode 1: The interview", there are more than 5 cue buttons, and `document.title` is "English at Work" (from the folder's `dir.info`).

### TP-LOAD-12 · Real external task over the network [P1 · device]
Without stubs and with the network, open `http://localhost:8101/task.html?t=//en/a2/eaw/eaw01.txt`.
Expected: the same as LOAD-11. The YouTube player loads in the left column, and the episode navigation ("Episode 1 of 34") is shown under the video. The console has no errors except Google Translate or YouTube noise and a `dir.info` 404 for folders that have none.

### URL: URL parameters (on FX-MAIN unless noted)

### TP-URL-01 · `s`, `e`, `c` [P0 · auto]
`t.task('main.txt', '&s=0:02&e=0:03&c=2')`.
Expected: From `#ReplayFrom` = `0:02`, To `#ReplayTo` = `0:03` and `#max-cues` = `2`.

### TP-URL-02 · `r` with `speed` [P1 · auto]
`&r=3&speed=1,0.5,0.8`.
Expected: `#rep-num` = `3` and `#speed-set` = `1,0.5,0.8`.

### TP-URL-03 · `r` without `speed` [P2 · auto]
`&r=3`.
Expected: `#rep-num` = `2` and `#speed-set` = `1, 0.7`. The default speed factors override `r`. *Known quirk Q2.*

### TP-URL-04 · `r=0` infinite loop [P1 · auto]
`&r=0`.
Expected: `#rep-num` = `0` and `players.infiniteLoop` is true.

### TP-URL-05 · `pause` [P1 · auto]
`&pause=0.5`.
Expected: the pause slider = `0.5`, and its label is "0.5x of the cue length".

### TP-URL-06 · `lang`, `tlang` [P1 · auto]
`t.task('plain.txt', '&lang=de&tlang=fr')`.
Expected: the speech language is `de` and localStorage `langCode` = `de`. Translate-to is `fr` and `translLangCode` = `fr`.

### TP-URL-07 · `record=1`, `stt` [P1 · auto]
`&record=1&stt`.
Expected: `#rec-switch` has the class `switch-on`, and `tstore.STT.switchIsOn` is true.

### TP-URL-08 · `nightmode=1` [P1 · auto]
Expected: `<body>` has the class `night-mode`, and localStorage `nightMode` = `1`.

### TP-URL-09 · `video-size=300` [P1 · auto]
Expected: `players.videoWidth` = 300, and localStorage `videoWidth` = `300`.

### TP-URL-10 · `from-words` [P2 · auto]
`t.task('plain.txt', '&from-words')`.
Expected: `gstore.calledFromWords` is true, and `gstore.vocabMode` = 4.

### START: the start page (`tasklist/default.txt`)

### TP-START-01 · Start with no text [P0 · auto]
Open `/task.html` and click "Start practicing".
Expected: the message "Enter the text first".

### TP-START-02 · Start with text only [P0 · auto]
Type "Hello world. This is a test." and, on a new line, "Second line here." into `#story`. Click "Start practicing".
Expected: the task reads "< back / Hello world. This is a test. / Second line here.". It has 3 sentences (`[data-sentence-index]`) and no player column. Click "< back": the form is back ("Turn a text into language practice"), and the text area still holds the typed text.

### TP-START-03 · Start with timestamps and media [P0 · auto]
Media field `/__fx__/tone.wav`; text "0:00 First line." and "0:02 Second line." on two lines; click "Start practicing".
Expected: two cues with `time` `0:00-0:02` and `0:02`. The text is "< back / First line. / Second line.". The player is visible, and its `src` ends in `/__fx__/tone.wav`.

### TP-START-04 · Sample buttons [P1 · auto]
Open "No text handy?" (the first chevron block) and click each sample button.
Expected:
- "A short text in German": the text starts "Shadowing ist eine effektive Methode", and the media field is empty.
- "A short text in two languages": the text starts with ":section: de" followed by "Shadowing ist", and it contains ":section: en".
- "A video with a transcript": the media field is `https://www.youtube.com/watch?v=7CeNTtbhYLs`, and the text has 18 lines, the first being "0:00 Let's start with the shape of the mouth.".

### TP-START-05 · Collapsible blocks [P1 · auto]
Expected: "No text handy?" and "How else can I use Audiodrill?" are both collapsed at first. Each chevron opens and closes only its own block.

### TP-START-06 · Inline URL field and local file [P1 · auto]
In "How else can I use Audiodrill?", type `/__fx__/tone.wav` into the URL field and click its submit button. Expected: the player `src` ends in `/__fx__/tone.wav`.
Reload, then choose a WAV file in `#open-media2` ("open a local file"). Expected: the player `src` starts with `blob:`.

### TP-START-07 · Links and arrows [P2 · auto]
Expected: the start page has links to `/?t=//en/a2/flatmates/bbc-flatmates-index.txt`, `/?t=//en/a2/eaw/eaw-index.txt`, `/?t=//en/voa.txt`, `/irrverbs`, `/?t=//en/grammar/articles1.txt`, `/?t=//en/pronun/pronun-index.txt`, `/?t=//zh/zh-index.txt`, `/words`, `/?t=/tasklist/live-tv.txt`, `/?t=/tasklist/live-radio.txt`, `/?game=new`, `?t=/tasklist/shadowing.txt`, `/tasks` and `/info/?show=feedback`. The arrow tips (`span.task-tip[ref]`) point, in order, to `topMenuBtn`, `topMenuBtn`, `new-task`, `share-link` and `edit-task`, and each target exists.

### TP-START-08 · Arrow tips on the start page [P1 · agent]
On `/task.html`, expand both blocks. Hover each dotted tip, scrolling it into view first: "system menu", "settings", "🗋 icon", "link icon", "Aa icon".
Expected:
- "system menu" and "settings" show an arrow (`.arrow`, flipped: `arrow-flip-x`) next to the ⋮ button in the top-right corner. It is visible, about 53×53 px.
- "🗋 icon", "link icon" and "Aa icon" add an arrow inside `#new-task`, `#share-link` and `#edit-task`. It is not visible (0×0), because the header is hidden on the start page. *Known quirk Q7.*
- Moving the mouse away hides the arrow.

### TP-START-09 · "this guide" opens the markup guide [P2 · agent]
On `/task.html`, expand both blocks and click "this guide" (in "4. Create your own tasks").
Expected: the URL becomes `/?t=/info/task-markup.txt`, and the task starts with "Create a task!" and "Explore how to add formatting and media to your learning activities with simple markup".

### TIPS: the practice tips under the task (FX-PLAIN)

### TP-TIPS-01 · Open the tips [P1 · agent]
Click the chevron button next to "Practice tips" (clicking the words themselves does nothing).
Expected: it opens "Start with listening and repeating after the speaker:" with three points: "Tap any word to hear, or", "Use a player to play sentences" and "Try out different player modes, e.g. shadowing(listening and repeating) sentences". Under them are two closed blocks, "Explore new vocabulary" and "⚙ Settings".

### TP-TIPS-02 · "player" and "shadowing" buttons [P1 · agent]
Expected: "player" opens the line reader in the mode "Play a line" and speaks "Plain task". After Escape, "shadowing" opens the reader in "Shadow a line", and "Speak here..." follows the line.

### TP-TIPS-03 · Nested blocks [P2 · agent]
Expected: "Explore new vocabulary" opens "Select any word or phrase to open extra tools:" with four points: "Listen to pronunciation", "Look it up", "See translation" and "Save it to your vocabulary". "⚙ Settings" opens "Playback speed 1x", "Voice:" (GB (1), US (2)) with 🔉, and "More settings".

### TP-TIPS-04 · Settings inside the tips [P1 · agent]
In "⚙ Settings":
- the speed slider `#setpbr2` at 0.8 sets the master speed (`#setpbr` = `0.8`, `masterPBR` = `0.8`), and its label reads 0.8;
- the voice `#voice-select-intask` set to "US (2)" sets the voice to `Fake en-US`, and the main voice select follows;
- on a fresh page where "player" and "shadowing" were not used, 🔉 (`#voice-test-intask`) speaks "Hi, this voice is Fake en-US. To change the speech rate, use the master speed control." with `Fake en-US` at rate 0.8 (changing the voice speaks it too). After "player" or "shadowing" was used, it speaks "Plain task" instead;
- "More settings" opens the top settings.

### HDR: task header, editor and files

### TP-HDR-01 · Header visibility [P1 · auto]
Expected: the header is shown on `plain.txt` (no x-vars) with its icons, and on `main.txt` (has `task-title`). It is hidden on `/task.html` (x-vars without a title). On `xvars.txt` the header is shown but the icons are hidden.

### TP-HDR-02 · Edit (Aa) and save [P0 · auto]
On `main.txt`, click Aa (`#edit-task`).
Expected: the editor `#infopage` opens with editable content, ✔ and ✖ are visible, and the focus is in the editor. The content starts with `<x-vars audio=/__fx__/tone.wav task-title="Fixture header">` and, on the next line, `### Fixture task`.
Change "Fixture task" to "Edited title" and click ✔. Expected: the editor closes, the heading is "Edited title" and the 3 cues are still there.

### TP-HDR-03 · Edit: discard, unchanged save, close [P1 · auto]
Expected:
- Edit something, then ✖: the editor closes and the task is unchanged.
- Open the editor and click ✔ without a change: the task is not re-rendered.
- Edit something, then the × close: the task is unchanged.

### TP-HDR-04 · Edit: bold and italic [P2 · auto]
In the editor add **Bold part** (as `<b>`) and *italic part* (as `<i>`), then ✔.
Expected: the task source contains `*Bold part* and ~italic part~`, and both render as bold and italic.

### TP-HDR-05 · New task [P0 · auto]
On `main.txt`, click 🗋 (`#new-task`).
Expected: the editor opens with the focus in the URL field `#media-url-input2`, and its text includes "Paste YouTube transcript lines below". ✖ leaves the task unchanged.
Open it again, enter `/__fx__/tone2.wav` in the URL field, append "0:00 First line here." and "0:02 Second line here.", then ✔. Expected: the text is "Source: /__fx__/tone2.wav / Practice the following lines / First line here. / Second line here.". The cues are `0:00-0:02` and `0:02`, and `tstore.startmedia` = `/__fx__/tone2.wav`.

### TP-HDR-06 · Print [P1 · auto]
Click the printer icon. Expected: `window.__printed` = 1.

### TP-HDR-07 · Download [P1 · auto]
On `main.txt`, click ⤓.
Expected: the file name matches `audiodrill task YYYY-MM-DD__HH_MM_SS.txt`. The content is exactly `original-url=/__fx__/main.txt` on the first line, then the FX-MAIN source.

### TP-HDR-08 · Download after New task [P2 · auto]
On `plain.txt`, make a New task with "0:00 Brand new line." and ✔, then click ⤓.
Expected: the file still holds "### Plain task" and not "Brand new line". *Known quirk Q3.*

### TP-HDR-09 · Share task [P0 · auto]
On `plain.txt`, click the share icon.
Expected: the clipboard holds `https://audiodrill.com?l=<base64>`. The base64 decodes to `players.currentTask` and contains `<))I am fine, thank you.`. The message "Link copied to clipboard" is shown.

### TP-HDR-10 · Open task file [P1 · auto]
Choose a file in 📁 (`#open-task`) with "### From file" and "<))File line one.". Expected: the text is "From file / File line one.".
Choose two files at once, the first starting with `original-url=/__fx__/plain.txt` followed by "### Downloaded" and "<))X.". Expected: the first file is used, its text is "Downloaded / X.", and `gstore.keptUrl` = `/__fx__/plain.txt`.

### TP-HDR-11 · Open a media file through 📁 [P1 · auto]
Choose a WAV in `#open-task`. Expected: the player `src` starts with `blob:`, and the player column is shown.

### TP-HDR-12 · New task does not load its media [P2 · auto]
On `plain.txt`, make a New task with the URL `/__fx__/tone.wav` and "0:00 First line here.".
Expected: 1 cue is built, but the player `src` is empty, and a click on the cue shows "Nothing to play!". *Known quirk Q4.*

### TP-HDR-13 · Header icon tooltips [P2 · agent]
On `plain.txt`, hover each header icon.
Expected: the native tooltip (`title`) reads "New task", "Edit task", "Print task", "Download task" (on the inner ↓), "Share task" and "Read lines". The 📁 icon is a file input. The icons are `div`s and are not keyboard-focusable (`tabIndex` -1), so Tab skips them; this is today's behaviour.

### DND: drag and drop

### TP-DND-01 · Drop a text file [P1 · auto]
On `plain.txt`, drag a `.txt` file over the page.
Expected: the drop zone `.dropzone` appears (it is hidden before). Dropping hides it and loads the dropped task.

### TP-DND-02 · Drop a media file, drag leave [P1 · auto]
Expected: dragging out (dragleave) hides the drop zone. Dropping a WAV loads it (`src` starts with `blob:`, `players.mediaType` = `audio`).

### MEDIA: playback (FX-MAIN; times in seconds of `tone.wav`)

### TP-MEDIA-01 · Cue click plays the cue [P0 · auto]
Click cue 2 ("Dogs like to…").
Expected: playback starts at ≈2.0–2.6 s. From = `0:02` and To = `0:03`. The cue loses its ▷ (`play-triangle`), gets the action color fill (`cue-playing`; teal by day, sage green at night) while it plays, its row is tinted (`task-line-playing`), and the play/stop button shows Stop. Only one cue has `cue-playing` at a time, and Escape removes it. Playback pauses at the cue end, at ≈3.0 s (±0.2).

### TP-MEDIA-02 · The default repeat loop [P0 · auto]
`&pause=0.5`; click cue 2 and wait until it finishes.
Expected: the messages appear in this order: "Playing 1 of 2", "Repeat what you heard", "Playing 2 of 2", "Repeat what you heard". The second play runs at rate 0.7. The position stays within 1.95–3.1 s. At the end every cue shows ▷ again, the button shows Play, and the rate is back to 1.

### TP-MEDIA-03 · One repetition [P1 · auto]
`&pause=0.5`; in Advanced set the repeat count to `1`.
Expected: the speed factors become `1`, localStorage `speedFactors` = `1`, and the messages are "Playing 1 of 1" then "Repeat what you heard".

### TP-MEDIA-04 · Infinite loop [P0 · auto]
`&r=0`; click cue 2 and wait 4.5 s.
Expected: "Looping continuously..." is shown, and the cue replays (it jumps back to its start at least once). Escape stops it: the player is paused and the message is cleared.

### TP-MEDIA-05 · Max cues chains cues [P1 · auto]
`&pause=0.3&c=2`, repeat count 1, click cue 2.
Expected: cue 2 plays (`0:02-0:03`), then cue 3 plays (`0:04-0:05`). From becomes `0:04`.

### TP-MEDIA-06 · Pause and resume the same cue [P0 · auto]
`&pause=0.3`; click cue 2, then click it again after 0.7 s.
Expected: playback pauses inside the cue (2.0–3.05 s), and the cue shows ▷. A third click resumes from the paused position (±0.25 s).

### TP-MEDIA-07 · Switch cue while playing [P0 · auto]
Click cue 1, then cue 3 while cue 1 plays.
Expected: From becomes `0:04`, and playback runs within 4.0–5.1 s.

### TP-MEDIA-08 · Escape stops [P0 · auto]
Click cue 2 and press Escape while it plays.
Expected: the player is paused, the loop has stopped (`players.looperInUse` false), and the button shows Play.

### TP-MEDIA-09 · Ctrl speed and hop keys [P1 · auto]
`&r=0`; play cue 3.
Expected: while left Ctrl is held, the rate is 0.5, and it returns to 1 on release. Pressing right Ctrl moves the position back by about 1 s (by at least 0.6 s).

### TP-MEDIA-10 · Play/stop button [P1 · auto]
`&s=0:04&e=0:05&pause=0.3`; in Advanced click ▶ (`#playstop-button`).
Expected: playback runs within 4.0–5.1 s and the button shows Stop. A second click stops playback, and the button shows Play.

### TP-MEDIA-11 · Nothing to play [P1 · auto]
Remove the media (`htmlPlayer.removeAttribute('src')`, `players.mediaState = 'none'`) and click a cue.
Expected: the message "Nothing to play!".

### TP-MEDIA-12 · YouTube cues [P0 · device]
Without stubs and with the network, open `/task.html?t=//en/a2/eaw/eaw01.txt` (or a YouTube task from the start page sample "A video with a transcript").
Click a cue. Expected: the YouTube player seeks to the cue start, plays the cue twice (the second time slower), shows "Playing 1 of 2", "Repeat what you heard" and "Playing 2 of 2", and stops at the cue end. Escape stops it. Dragging the column divider changes the video width.
Headless YouTube often refuses to play; then report NOT VERIFIED.

### ADV: advanced loop settings (FX-MAIN, settings open, Advanced expanded)

### TP-ADV-01 · Expand and collapse [P1 · auto]
Expected: Advanced settings are collapsed at first. Clicking the title expands and collapses them, and so does the chevron.

### TP-ADV-02 · Time knobs [P1 · auto]
Set the player time to 1.5 s and click the From knob: From = `0:01.5`. Set it to 4 s and click the To knob: To = `0:04`.

### TP-ADV-03 · Copy start/stop [P1 · auto]
`&s=0:02&e=0:03`.
Expected: the copy button puts `0:02-0:03 ` (with a trailing space) on the clipboard. Shift+click copies To into From: From = `0:03` and To = `0:03`.

### TP-ADV-04 · Copy into the open editor [P1 · auto]
With the New task editor open, click the copy button. Expected: `0:02-0:03` is appended at the end of the editor text.

### TP-ADV-05 · Share fragment [P1 · auto]
`&s=0:02&e=0:03`; click share fragment.
Expected: the clipboard holds `https://audiodrill.com?m=/__fx__/tone.wav&s=0:02&e=0:03&speed=1,0.7`, and "Link copied to clipboard" is shown. On `plain.txt` (no media) the same button shows "No video/audio to share".

### TP-ADV-06 · Hop back and forward [P0 · auto]
The hop time defaults to `1`. At 4 s: hop back gives 3 s, hop forward gives 4 s. With the hop time 0.5, hop forward gives 4.5 s. Alt+hop back moves 7 × 0.5 s, to 1.0 s (±0.05).

### TP-ADV-07 · Time mark [P1 · auto]
At 2.34 s, click 🕑. Expected: the clipboard holds `2.3` and a new line, and the message is "2.3 copied to clipboard".

### TP-ADV-08 · Pause factor slider [P0 · auto]
Expected: the default is `1.5`, labelled "1.5x of the cue length". Value 0 → "0 (no pause)", 4 → "4x of the cue length", 0.8 → "0.8x of the cue length". `players.pauseFactor` follows the slider.

### TP-ADV-09 · Long-fragment threshold [P1 · auto]
Expected: the threshold defaults to `20`, and the "loop long fragments" switch is off. With the threshold 0.5, cue 2 plays once (no "Playing 2 of 2"). With the switch on, it loops ("Playing 2 of 2").

### TP-ADV-10 · Minimum silence [P2 · auto]
Expected: the default is `700`, and the pause extender has 0.7 s. Set 500 and fire `change`: the audio and video extenders both get 0.5.

### TP-ADV-11 · Post-recording actions [P1 · auto]
Expected: the field defaults to `0.7U, 0.7O, U, O`, so `players.postRecActions` = `0.7u, 0.7o, u, o`. Typing `U,O` makes it `u, o`.

### TP-ADV-12 · Play muted instead of pausing [P1 · auto]
Turn on "Play muted fragment instead of pausing".
Expected: `players.pauseType` = `playmute`, and `#pause-box` is hidden, including the switch itself. *Known quirk Q5.* Turning it off through the DOM brings back the pause box and `pause`.

### TP-ADV-13 · Media URL and local media [P1 · auto]
Expected: entering `/__fx__/other.wav` and clicking 🔍 loads it. Choosing a WAV with "a local file" (`#open-media`) loads a `blob:`.

### TP-ADV-14 · Speed factors and repeat count [P1 · auto]
Expected: typing `1, 0.8, 0.6` sets the repeat count to `3` and stores `speedFactors`. A repeat count of 4 turns the factors into `1, 0.7, 1, 0.7`.

### TP-ADV-15 · Advanced labels and tips [P2 · agent]
Expand Advanced and read it top to bottom.
Expected: the labels are, in order, "Looping", "From … to …" (each with its `|||` knob and 📄 copy button), "Replay speed factors ℹ", "Loop _ cue(s) _ time(s).", "Hop _ sec or", 🕑, "Loop fragments longer than _ sec.", "Pause", "Minimum silence duration (ms)", "Pause factor", "Misc.", "Post-recording actions ℹ", "Play muted fragment instead of pausing (and ignore pause factor)", "Font size", "No task list? You can loop audio/video fragments manually. Just load the audio or video from the Internet..." and "... or from a local file.". Each ℹ opens its tip on hover (desktop) and on tap (375 px):
- the speed factors ℹ starts "Comma-separated speed factors determine the number";
- the post-recording ℹ starts "Comma-separated actions to be performed after reco…".

### STREAM: radio and TV lists

### TP-STREAM-01 · Radio list [P1 · auto]
Open `/task.html?t=/tasklist/live-radio.txt`.
Expected: `document.title` is "Radio stations" (the task header is hidden) and at least 40 stations are listed (`a.cue[url]`). Clicking the first station sets the player `src` to its `url`, sets `players.stream`, and shows the station name in `#player-title`.

### TP-STREAM-02 · TV list [P1 · auto]
Open `/task.html?t=/tasklist/live-tv.txt`.
Expected: `document.title` is "TV news channels", with at least 30 channels, at least 20 of them YouTube links.

### TP-STREAM-03 · A radio stream really plays [P1 · device]
With the network, open the radio list and click 2–3 stations that resolve (the two ABC stations at the top may not resolve; try others, for example CKNW or LBC).
Expected: audio plays within a few seconds. The player moves into a sticky bar, `#x-audio-box`, with the station name, × , HOP buttons and a SPEED slider. Escape stops the audio, and × (`closeXaudio()`) closes the bar. Offline (with the stubs), the first station clicked on a fresh page fails and the bar stays hidden; a second failed click on the same page may show the bar. Compare a station that does not answer with the baseline: the changed version must show the same message or state.

### TP-STREAM-04 · A TV channel plays [P1 · device]
With the network, open the TV list and click a channel.
Expected: the YouTube live player loads and plays. Escape stops it.

### SET: settings

### TP-SET-01 · Settings tag and panel [P0 · auto]
On `main.txt`:
- The tag "Settings" (`#settings-sign`) is visible and the panel is closed.
- Clicking the tag opens the panel `#playerManualControls`, hides the tag and stores `showSettings` = `1`.
- The header row of the open panel (`#playerManualControlsTag`) closes it and stores `showSettings` = `0` (closed by the learner). The arrow is at the right edge both open and closed, and there is no × in this panel.

### TP-SET-02 · Panel content in order [P0 · auto]
Expected: the open panel shows, in this order, "Speech recording allowed", "Master speed rate", "Speech Language:", "Voice:", "TTS on selection/click", "Dictionary audio on click", "Translate to" and "Text action", plus the "Advanced settings" title.

### TP-SET-03 · Master speed [P0 · auto]
Expected: `#setpbr` defaults to `1`. At 0.75 the player rate is 0.75, `masterPBR` = `0.75`, and the label `#current-pbr` reads `0.75`.

### TP-SET-04 · Speech language [P1 · auto]
Expected: the language select lists `cs de en es fr it pl ru zh` (the stub voices), and the voice select for English shows "GB (1)" and "US (2)". Choosing `de` selects the voice "Fake de-DE", stores `langCode` = `de` and leaves one voice option, "DE".

### TP-SET-05 · Voice and voice test [P1 · auto]
Choose "US (2)" (`Fake en-US`).
Expected: `pickedVoices` = `{"en":"Fake en-US"}`. Clicking 🔉 speaks "Hi, this voice is Fake en-US. To change the speech rate, use the master speed control." in `en-US` at rate 1.

### TP-SET-06 · Dictionary audio on click [P1 · auto]
Expected: `useDictionaryAudio` is `0` at first. Turned on, it stores `1` and the switch gets `switch-on`. Clicking the word "weather" then requests `https://audio.oxforddictionaries.com/en/mp3/weather_gb_1.mp3`, and there is no TTS.

### TP-SET-07 · TTS on selection/click off [P1 · auto]
Expected: `TTSOnClick` is `1` at first. Turn dictionary audio on, then turn TTS on selection/click off: `TTSOnClick` = `0`, `useDictionaryAudio` = `0`, and both switches are off.

### TP-SET-08 · Speech recording switch [P1 · auto]
Expected: off at first. Turned on, the switch has `switch-on` and `players.pauseType` = `pause+record`.

### TP-SET-09 · Text action [P1 · auto]
Expand "✦ Text action".
Expected: the Prompt and URL fields are shown, and the URL defaults to `https://chatgpt.com/?q={{prompt}}`. Change them to `Define {{text}}` and `https://example.com/?q={{prompt}}`, then click outside: `textActionPrompt` and `textActionUrl` hold the new values. Select "weather" and click ✦: the new tab opens `https://example.com/?q=Define%20weather`.

### TP-SET-10 · Top settings: open and close [P0 · auto]
Expected:
- ⋮ → Settings opens `#top-controls`, labelled "Settings", with the font size control.
- × closes it.
- Ctrl+`,` opens it again, and Escape closes it.
- After Ctrl+`,` again, a click outside closes it.

### TP-SET-11 · Top settings on a task without media [P1 · auto]
On `plain.txt`, press Ctrl+`,`.
Expected: the top settings hold `#rec-switch`, `#setpbr`, `#speed-set`, `#language-select`, `#voice-select`, `#tts-click-switch`, `#use-dic-switch`, `#tr-language-select` and `#input-fsize-set`.

### TP-SET-12 · Font size [P1 · auto]
In the top settings: the font size defaults to `16`. Setting 20 makes the task font `20pt`, stores `fontSize` = `20` and shows `20` in the label.

### TP-SET-13 · Column divider [P1 · auto]
At 1280 px. Expected: the width is 400 at first, and there are no size buttons under the player. The divider `#col-splitter` sits between the two columns. Dragging it 200 px to the right makes the player 600 px wide, the divider stays under the pointer, and `splitWidth` = `600`. Dragging to the left edge stops at 240; on an audio task (`main.txt`) dragging to the right edge stops where the task column is 360 px wide, and on a video task a drag 40 px or more past that point wraps the text below the player (TP-SET-19). A click without movement changes nothing. The one-time hint (TP-SET-18) moves only the grip, never the divider box or the widths. At 700 px or less, and on `plain.txt`, the divider is not displayed.
By hand also: drag across a YouTube video (`eaw01`) and release over it; no text gets selected; on `?m=` the divider is at the right edge of the full-width video, and dragging it left brings back two columns; on a touch screen above 700 px a finger drags it. A video never gets taller than 85% of the window. After narrowing the window the task column keeps 360 px, and widening it again restores the dragged width.

### TP-SET-15 · `show-settings` does not open the panel [P1 · agent]
Fresh profile. Use the snapshot series, whose `dir.info` has `x-vars: show-settings`: open `/task.html?t=/_content/en/a2/eaw/eaw01.txt` (skip the case if `_content/` is missing).
Expected:
- First visit: the panel `#playerManualControls` is closed, the "Settings" tag is shown and `showSettings` is absent.
- Open it with the tag and reload: it is open (`showSettings` = `1`).
- Close it with the header row and go to the next episode with "Next ›": it stays closed (`showSettings` = `0`).
- A task with `<x-vars hide-settings>` closes the panel and leaves `showSettings` as it was.

### TP-SET-14 · Settings tips [P2 · agent]
Hover the tips in the panel.
Expected:
- master speed ℹ: starts "Actual playback speed depends on master speed rate";
- "TTS on selection/click": starts "Enable text-to-speech for the clicked word or sele…";
- "Dictionary audio on click": starts "Play dictionary audio for the clicked word (Englis…";
- "Translate to": "Choose the target language for translation".

### TP-SET-16 · Divider reset and priority [P1 · agent]
On `main.txt` drag the player to about 600 px.
Expected:
- With `&video-size=300` the player is 300 px and `splitWidth` is unchanged.
- On `/task.html?t=/tasklist/default.txt` (its x-vars set `video-size=-1`) there is no player column and no divider.
- On a task whose x-vars set `video-size` (for example `/task.html?t=/tasklist/live-tv.txt`), the dragged width wins.
- Double-clicking the divider removes `splitWidth` and returns to the task's own size (400 on `main.txt`), also after a reload.
- At 1920 px the two columns fill the page, before and after a drag; dragging 50 px left from the default makes the player 50 px narrower (350).
- On `?m=` (full-width video) the ⋮ menu button still opens the menu, with a mouse and on a touch screen, also after scrolling the page; the divider lies under the open menu.

### TP-SET-17 · Divider from the keyboard [P1 · agent]
On `main.txt`, Tab to the divider (it shows a focus ring).
Expected: → makes the player 20 px wider, Shift+→ 100 px, ← narrows it; Home goes to 240 and End to the widest; → at the widest width on a video task wraps the text below the player and ← returns to the widest two-column width (TP-SET-19); Enter resets to 400. Each step except Enter stores `splitWidth`. The page does not scroll, and with the line reader open Shift+arrows on the divider do not move the reader. `aria-valuenow`, `aria-valuemin` and `aria-valuemax` follow the width.

### TP-SET-18 · Divider handle, line and hint [P2 · agent]
On a clean profile at 1280 px, open a task with video (`live-tv.txt`).
Expected:
- The handle nudges sideways twice (a Web Animations animation on `.col-grip`, about 700 ms), then rests; `splitHintSeen` = `1`. The divider's bounding box and both column widths do not change.
- A reload, or another task, does not nudge. On a clean profile, after one drag, a key step or a reset, there is no nudge. With `reduced_motion='reduce'` there is no nudge and no `splitHintSeen`. At 700 px or less, and on `plain.txt`, there is no nudge and no key.
- At rest no line shows along the gap. On hover (fine pointer), keyboard focus and while dragging, the pill turns to the action color (teal by day, sage green at night) and a 1 px line shows along the full gap height, above and below the pill but not inside it (the pill is filled with the page color). With reduced motion these switch without a fade.
- In the full-width layout (TP-SET-19) the handle is hidden at rest, so the hint does not play there and `splitHintSeen` is not written.
- Day and night: the handle is visible on both cards.

### TP-SET-19 · Text column wraps below the player [P1 · agent]
On a video task (`live-tv.txt`, or `eaw01` from the snapshot) at 1280 px.
Expected:
- Drag the divider 20 px past the widest two-column position: two columns, task column 360 px. 60 px past: the video is full width without a card, the text is below, the divider is at the right edge of the video (`#page-row.video-full`), and `splitWidth` is the full width. Drag back left: two columns, the player follows the pointer, without flicker.
- With focus on the divider at the widest width, → wraps, ← returns to the widest two-column width; → while wrapped does nothing. The page does not scroll.
- Reload in the wrapped state shows the full-width video again. Double-click, or Enter, returns to the task's own size beside the text. `&video-size=300` wins over the saved state.
- The full-width layout looks like this: the video alone, fully inside the window (its left edge at x=0 and its right edge at the window width at 1280 px, `scrollWidth` equal to the window width, also with the YouTube iframe of `eaw01`), on a black band as wide as the window and exactly as tall as the video, in day and night (a video narrower than the window, as at 1920×950 or 1280×500, has black sides, with no light or black sliver under it); the settings bar, the open settings panel and the text card are on the normal page background (day and night); an audio `?m=` link has no black area, and dragging back to two columns removes the band; the ⋮ button is white over the video and dark when the page is scrolled over the text. The divider is a 16×72 px box at the video's right edge, centered on the video: with a mouse the pill shows faintly while the pointer is over the video and fully on its own hover and on focus; pressing the right edge 100 px above or below it drags nothing; with a touch screen above 700 px it is always faintly visible. On a phone (375 px) the page looks as on HEAD.
- On an audio task (`main.txt`) and in a window so short that the 85% height cap binds (1280×500) a far drag stops at the limit and does not wrap. `?m=` behaves as before. The text column does not wrap by itself when the window is narrowed.

### PERSIST: settings survive a reload

### TP-PERSIST-01 · Settings kept after reload [P1 · agent]
On `main.txt`, open the settings and set master speed 0.75, speed factors `1, 0.5`, Translate to `pl`, TTS on selection/click off and font size 20 (top settings). Then reload.
Expected:
- localStorage: `masterPBR` = `0.75`, `speedFactors` = `1, 0.5`, `translLangCode` = `pl`, `TTSOnClick` = `0`, `useDictionaryAudio` = `0`, `fontSize` = `20`, `showSettings` = `1`.
- On the page: the player rate is 0.75, `#setpbr` = `0.75`, `#speed-set` = `1, 0.5`, Translate to = `pl`, the TTS switch is off, the task font is `20pt`, and the settings panel is still open.

### TP-PERSIST-02 · Speech language: stored vs task language [P1 · agent]
On `plain.txt` (no `:lang:`), set the language to `de` in the top settings and reload. Expected: the language is `de`, `langCode` = `de`, and the voice is `Fake de-DE`.
Then open `main.txt` (`:lang:en`). Expected: the language is `en` (the task language wins), and `langCode` becomes `en`.

### TP-PERSIST-03 · Picked voice [P1 · agent]
On `main.txt`, choose `Fake en-US` and reload. Expected: the voice is still `Fake en-US`, and `pickedVoices` = `{"en":"Fake en-US"}`.

### TP-PERSIST-04 · Player width [P2 · agent]
On `main.txt`, drag the divider until the player is about 600 px wide, then reload. Expected: `players.videoWidth` is the dragged width, and `splitWidth` holds it.

### TP-PERSIST-05 · Text action [P2 · agent]
Change the prompt and URL as in SET-09 and reload. Expected: both fields show the saved texts, and ✦ uses them.

### TP-PERSIST-06 · Keys written by the page [P2 · agent]
On a fresh context, load `main.txt`.
Expected: localStorage holds `langCode` = `en`, `fontSize` = `16`, `videoWidth` = `400`, `translLangCode` = `es`, `nightMode` = `0`, `useDictionaryAudio` = `0` and `TTSOnClick` = `1`, and nothing else besides keys starting with `/`. A new key needs a new case.

### THEME: day and night

### TP-THEME-01 · Footer day/night button [P0 · agent]
On `main.txt`, scroll to the footer. The button reads "☼ Day mode". Click it.
Expected:
- `<html>` and `<body>` get the class `night-mode`, `nightMode` = `1`, and the button reads "☾ Night mode".
- The body background is `rgb(0, 0, 0)`, and the task text color changes from `rgb(47, 79, 79)` to `rgb(119, 102, 51)`.
- After a reload, the page is still in night mode. `<html>` already has `night-mode` at `DOMContentLoaded` (check it with an init script), so there is no white flash.

### TP-THEME-02 · Shift+F11 [P1 · agent]
In night mode, press Shift+F11. Expected: the page returns to day mode, `nightMode` = `0` and the button reads "☼ Day mode".

### TP-THEME-03 · `?nightmode=1` [P1 · agent]
Same as URL-08.

### TP-THEME-04 · Night mode covers every surface [P1 · visual]
In night mode, open in turn: the task (`main.txt`), the settings panel with Advanced, the top settings, the selection tooltip, the translate tip, the line reader with a shadow mode, the editor, the start page and the footer.
Expected: every `[data-themeable]` surface is dark: `body`, `#screen-cover`, `#topMenuBtn`, `#top-controls`, `#settings-sign`, `#playerManualControls`, `#task-header`, `#taskBox`, `#transcriptText`, `#practiceTips`, `#episode-nav`, `#x-audio-box`, `#tts-overlay-controls`, `#infopage` and `#bottomMenu`. No other white panel and no unreadable text. The page and cards are black, the text olive-gold (`#aa9458`), headings and links sage green (`#8ea886`), and nothing is teal or shows the dim `#776633`, `#565` or `#444` text. Today the three practice-tips panels (`rgb(255, 250, 240)` with the day text color), the selection tooltip and the translate tip stay light (*known quirk Q10*). Compare with the baseline screenshots.

### WORD: clicking and selecting words (FX-MAIN)

### TP-WORD-01 · Click a word [P0 · auto]
Click "weather". Expected: exactly one utterance, "weather" in `en`, and no tooltip.

### TP-WORD-02 · Ctrl/⌘+click a word [P1 · auto]
⌘+click "weather" (Ctrl+click off macOS; on macOS Chromium turns Ctrl+click into a right click).
Expected: the line reader opens on that line and speaks "The weather is nice today.".

### TP-WORD-03 · The <)) line button [P0 · auto]
Click the speaker button before "The weather is nice today.". Expected: it speaks "The weather is nice today.".

### TP-WORD-04 · Selection tooltip [P0 · auto]
Double-click "weather".
Expected: `#chunk-tooltip-menu` appears above the selection and inside the task box. Its buttons, in order, are `speak-btn` (🔉), `ask-ai-btn` (✦), `search-btn` (🔎), `translate-btn` (文A) and `add-to-vocab-btn` (📖). The selection alone does not speak.

### TP-WORD-05 · Tooltip 🔉 [P0 · auto]
Select "nice today" and click 🔉. Expected: it speaks "nice today".

### TP-WORD-06 · Tooltip ✦ Ask AI [P1 · auto]
Select "weather" and click ✦. Expected: a new tab opens `https://chatgpt.com/?q=` followed by the URL-encoded prompt `Briefly explain "weather", write popular collocations and 4 sentence examples. If needed, add transcription and translation.`

### TP-WORD-07 · Tooltip 🔎 [P1 · auto]
Expected: a new tab opens `https://www.google.com/search?q=definition+weather`.

### TP-WORD-08 · Tooltip 文A click [P1 · auto]
Select "nice today" and click 文A. Expected: a new tab opens `https://translate.google.com/?sl=auto&tl=en&text=nice%20today&op=translate`.

### TP-WORD-09 · Hide the tooltip [P0 · auto]
Expected: Escape hides the tooltip (its `top` becomes -100px). A click outside hides it too.

### TP-WORD-10 · No tooltip outside the task text [P1 · auto]
Select "Fixture header" in the header. Expected: no tooltip.

### TP-WORD-11 · TTS on click off [P1 · auto]
Turn off "TTS on selection/click" and click a word. Expected: nothing is spoken.

### TP-WORD-12 · Word in a language section [P2 · auto]
On `sections.txt`, click "Morgen". Expected: it speaks "Morgen" in `de`.

### TP-WORD-13 · Tooltip on a touch screen [P1 · agent]
At 375 px (`mobile=True`), double-tap "weather" (or select it with `select_text`).
Expected: the tooltip appears above the word and fully inside the screen (no part cut off at the left or right edge), and each button can be tapped. Tapping outside hides it.

### TRANS: translation

### TP-TRANS-01 · Hover 文A [P0 · auto]
Select "today" and hover 文A.
Expected: the tip shows "FX-TRANSLATION" (the best-quality match). Its links are `https://translate.google.com/?sl=auto&tl=es&text=today&op=translate`, `https://bing.com/translator?to=es&text=today` and `https://deepl.com/translator#en/es/today`. It requests `https://api.mymemory.translated.net/get?q=today&mt=1&langpair=en|es`, and its language select shows `es`.

### TP-TRANS-02 · Change the language in the tip [P1 · auto]
Choose `de` in the tip.
Expected: a new request with `langpair=en|de`, `translLangCode` = `de`, the settings select follows, and the links use `tl=de`. Choosing `en` shows "Same source and target language!".

### TP-TRANS-03 · Task vocabulary comes first [P1 · auto]
On `vocab.txt`, hover 文A on "weather". Expected: "pogoda", and no MyMemory request.

### TP-TRANS-04 · Translate to [P1 · auto]
Expected: on `main.txt` it defaults to `es`, and `translLangCode` = `es`. Choosing `pl` stores it. With `&tlang=en` (the same as the task language), it falls back to `es`.

### TP-TRANS-05 · Language sections [P1 · auto]
On `sections.txt`:
- The de section is shown. The original is `de`, the target is `en`, and the target list is `off`, `de` (hidden) and `en`. Choosing `en` stores `sectionTLang` = `en`.
- ⇄ shows "Good morning. How are you?", with the original `en`, the target `de` and the speech language `en`.
- Choosing the original `de` shows the German text again.
- The target `off` stores `sectionTLang` as empty.

### TP-TRANS-06 · `?section=1` [P1 · auto]
Expected: the second section (en) is shown, and the speech language is `en`.

### TP-TRANS-07 · Line reader 文A [P2 · auto]
On `plain.txt`, open the reader and click its 文A.
Expected: the page error "Cannot read properties of null (reading 'appendChild')", no translation request and nothing shown. *Known quirk Q6.*

### VOCAB: vocabulary

### TP-VOCAB-01 · A :vocab: section [P1 · auto]
On `vocab.txt`.
Expected: the entries are "weather = pogoda" and "park", both marked (`mark`) in the text. ":vocab:" is not shown as text. The top settings show the vocab box with mode `1` ("hover meanings").

### TP-VOCAB-02 · Ctrl+. cycles the mode [P1 · auto]
Expected: seven presses give "show meanings", "hover originals", "hide originals", "plain hover", "off", "highlight" and "hover meanings".

### TP-VOCAB-03 · Look up and add [P1 · auto]
Select "walk" and click 📖.
Expected: the page "Look up walk" opens, with "Dictionaries", "Thesauri", "Collocations" and "Translate with Google, Bing, Deepl" and the field `#vocab-meaning-input`. Type "spacerowac" and press Enter:
- the entries become "weather = pogoda", "park", "walk = spacerowac" and " We *walk* in the park.";
- the task source ends with the new `:vocab:` block;
- the page closes, and "walk" is marked.

### TP-VOCAB-04 · Added words are not saved [P2 · auto]
Expected: after VOCAB-03 and a reload, the entries are back to "weather = pogoda" and "park".

### TP-VOCAB-05 · Vocab modes look right [P2 · agent]
On `vocab.txt`, cycle all 7 modes with Ctrl+. and, in each mode, look at "weather" and "park" and hover them.
Expected: each mode looks and behaves as on the baseline (take a screenshot of each mode on both). In the default mode, "hover meanings", both words are marked.

### CLOZE: gaps and dropdowns (FX-MAIN: gap 0 "run => r__", gap 1 "blue/azure", gap 2 "Anna", dropdown is | **are | am)

### TP-CLOZE-01 · Hint gap [P0 · auto]
Expected: gap 0 shows `r__` and gaps 1–2 are empty. Focusing gap 0 leaves `r`. Leaving it without a change restores `r__`, with no color.

### TP-CLOZE-02 · Checking rules [P0 · auto]
For each value: click gap 0, select all of its content (on the first focus it is the hint letter `r`, later the previous value), type the value so that it replaces the content, and press Enter:
- `run`, `Run`, ` run ` and `they run` turn green; the value becomes `run`.
- `RUN.`, `run!` and `rn` turn red; the value is kept.

### TP-CLOZE-03 · Alternatives; Enter and Tab [P0 · auto]
Gap 1:
- `azure` + Tab is green;
- `Blue` + Enter is green, and the value becomes `blue`;
- `green` + Tab is red.
An empty gap 2 + Tab gets no color.

### TP-CLOZE-04 · Re-focus [P1 · auto]
After a green `run`: focusing removes the color, and Tab colors it green again.

### TP-CLOZE-05 · Dropdown [P0 · auto]
Expected: the options are "", "is", "are" and "am" (no `**`). `is` → red, with the class `no-border red`. Opening it again (mousedown) clears the choice. `are` → green.

### TP-CLOZE-06 · Toggle gaps on desktop [P0 · auto]
Type `grey` into gap 1, then turn on Toggle gaps.
Expected:
- The gaps show `run`, `blue/azure` and `Anna`, and the dropdown shows `are`, all with the class `view-cloze-answers` (the answer is visible on hover).
- The message "Hover the mouse to see the answer" is shown.
- Turning it off restores `r__`, `grey` (red) and an empty gap, and the dropdown is empty again.

### TP-CLOZE-07 · Toggle gaps on touch [P1 · auto]
At 375 px with touch, tap Toggle gaps.
Expected: the answers show in green, and tapping again restores the learner's input.

### TP-CLOZE-08 · text-cloze mode [P1 · auto]
On `textcloze.txt`.
Expected: "apple" and "pear" are shown as plain words, with no inputs. Toggle gaps turns them into empty inputs (the second with the placeholder `p__`), and `apple` + Tab turns green. Toggling back shows the words again.

### TP-CLOZE-10 · Gap and dropdown appearance [P2 · visual]
On `main.txt`, day and night: look at the gaps and the dropdown before answering, answer one of each right and wrong, then move to them with Tab.
Expected: unanswered fields have a tinted fill and border (teal by day, dark olive with a muted green border at night) with the normal text color (a hint such as `r__` too). A right answer turns the border and text green, a wrong one red, also on the dropdown. A field with keyboard focus has an outline in the action color. Nothing but the "view gaps" answers is light in night mode.

### TP-CLOZE-09 · Gap width and keyboard flow [P1 · agent]
Type a long answer into gap 2, then press Tab.
Expected: the gap's width after the change is the same as on the baseline for the same text, and Tab moves the focus to the next control in the same order as on the baseline. At 375 px, the focused gap is not covered by fixed elements.

### TTS: the line reader (FX-PLAIN lines: 0 "Plain task", 1 "Good morning, how are you?", 2 "I am fine, thank you.")

### TP-TTS-01 · Open [P0 · auto]
Click 🗣 (`#tts-lines-btn`).
Expected: the reader `#tts-overlay-controls` opens in the mode "Play a line" (`sentence`), speaks "Plain task" at rate 1 and marks it. ◀ is disabled and ▶ is enabled.

### TP-TTS-02 · Move between lines [P0 · auto]
Expected:
- ▶ speaks line 1 at rate 1 and marks it.
- Play again repeats it at 0.7.
- Shift+→ speaks line 2, and ▶ becomes disabled.
- Shift+← speaks line 1, and ◀ speaks line 0.

### TP-TTS-03 · Play/pause [P1 · auto]
Set `window.__ttsDur = 3000` and click ▶.
Expected: the pause icon shows while speaking. Clicking play/pause shows the play icon and stops the speech (`speechSynthesis.speaking` is false).

### TP-TTS-04 · Play all text [P0 · auto]
Expected: from line 1, lines 1 and 2 are spoken once each at rate 1.

### TP-TTS-05 · Play all (reps) [P1 · auto]
Expected: line 1 at 1 then 0.7, then line 2 at 1 then 0.7.

### TP-TTS-06 · Shadow a line [P0 · auto]
Mode "Shadow a line", ▶ to line 1.
Expected: after the line, "Speak here..." is shown, and recognition is on with the source `TTS_LINES`. `__sttSay('good morning how are you')` shows the line plus a feedback emoji (`#stt-feedback`) and replays it at 0.7. The reader stays on line 1.

### TP-TTS-07 · Shadowing, wrong answer [P1 · auto]
`__sttSay('good morning')`.
Expected: "Good morning" is kept, "how are you" is not filled in, and there is no replay.

### TP-TTS-08 · Shadow all text [P1 · auto]
From line 0, after the matching answer "plain task".
Expected: the reader moves to line 1 and speaks it.

### TP-TTS-09 · Shadow & hide [P1 · auto]
Set `__ttsDur` to 2500 and press ▶.
Expected: "Listen..." is shown, and the current line is hidden (`view-cloze-answers`). After ▶ again, only the new line is hidden.

### TP-TTS-10 · No speech recognition [P1 · auto]
`stt=False`. Expected: the mode list shows only "Play a line", "Play all text" and "Play all (reps)".

### TP-TTS-11 · Close [P0 · auto]
Expected: × closes the reader and removes the line marking. Escape also closes it.

### TP-TTS-12 · Click a line while the reader is open [P1 · auto]
Click "fine". Expected: the reader moves to line 2 and speaks it.

### TP-TTS-13 · Unsupported language [P2 · auto]
`/task.html?txt=ja/Konnichiwa`, then 🗣. Expected: the message "JA language is not supported".

### TP-TTS-14 · Reader controls and tips [P1 · agent]
Open the reader on `plain.txt` and hover each control.
Expected:
- ◀ "Previous sentence (Shift + ←)";
- play/pause "Play/pause";
- ▶ "Next sentence (Shift + →)";
- the reader's speed slider (`#setpbr-tts-overlay`) behaves as on the baseline: compare the rate of the next utterance in `t.tts()`;
- 文A "Translate sentence";
- each mode option shows its title. For example, "Play a line" reads "Replay the line at multiple speeds (see Replay speed factors in the settings)".
At 375 px, the reader bar fits the screen width. Today the sizes are ◀/▶ 23×23, play/pause 32×32 and 文A 18×20; none may get smaller.

### TP-TTS-15 · Real voices [P1 · device]
Without stubs, in a browser that has voices (headed Chrome, or a human): open `plain.txt`, then 🗣 → "Play all text".
Expected: each line is spoken aloud in an English voice and marked while it is spoken, and the reader stops after the last line. Voice test 🔉 in the settings speaks with the chosen voice.

### STT: voice input

### TP-STT-01 · Focus a gap: voice input offer [P1 · agent]
On `main.txt` (with STT), click gap 1.
Expected: "You can use voice input" is shown for about 1 s. Then the gap toolbar `#gap-tools-box` appears, with a language select (`#langSelectClone`: cs, de, en, es, fr, it, pl, ru, zh) and the 🗣 switch titled "Voice input is OFF".

### TP-STT-02 · Voice answer into a gap [P1 · agent]
Turn on the 🗣 switch (title "Voice input is ON"). Focus another gap, then gap 1 again, and wait 2.5 s until recognition runs.
Expected:
- `__sttSay('azure')`: gap 1 shows `azure` in green, and the answer is spoken ("azure", `en-GB`).
- `__sttSay('green')`: it shows `green` in red, with nothing spoken.

### TP-STT-03 · No speech recognition [P1 · agent]
`stt=False`, click gap 1. Expected: the gap toolbar shows the language select but no 🗣 switch.

### TP-STT-04 · Language select in the gap toolbar [P2 · agent]
Choose `de` in `#langSelectClone`. Expected: the speech language becomes `de` (the main select and `langCode`).

### TP-STT-05 · Real microphone [P1 · device]
A human (or headed Chrome with a microphone): on `main.txt`, turn voice input on, focus gap 0 and say "run".
Expected: the gap fills with "run", turns green and the word is spoken back. In the reader, "Shadow a line" accepts a spoken line. When microphone access is blocked, the message is "For voice input, allow microphone access in your browser".

### REC: speech recording

### TP-REC-01 · Recording switch changes the pause [P1 · agent]
Same as SET-08 (`pause+record`).

### TP-REC-02 · Record and play back [P1 · device]
With a microphone: on `main.txt`, turn on "Speech recording allowed", keep the post-recording actions `0.7U, 0.7O, U, O`, and click cue 2.
Expected: after the cue plays, your speech is recorded during the pause. Then it plays your recording at 0.7, the original at 0.7, your recording, and the original. Escape stops it at any point.

### TP-REC-03 · No microphone [P2 · device]
Without a working microphone, turn on "Speech recording allowed".
Expected: the message "Please check the microphone", and the switch turns itself off.

### EPI: episodes (FX-EPISODE)

### TP-EPI-01 · Episode navigation [P1 · agent]
Open `/task.html?t=/__fx__/ep/ep02.txt`.
Expected: the episode navigation `#episode-nav` (a `<nav aria-label="Episodes">`) reads "‹ Previous", "Episode 2 of 3", "Next ›" and "All episodes". "‹ Previous" is a link to `/?t=/__fx__/ep/ep01.txt`, "Next ›" to `/?t=/__fx__/ep/ep03.txt` and "All episodes" to `/?t=/__fx__/ep/ep-index.txt`; each can be reached with Tab. `document.title` is "Fixture series" (from `dir.info`). The text is "Episode two / Folder text one / Second episode line.": `{txt1}` is filled in from `dir.info`. `dir.info` has `x-vars: show-settings`, which opens nothing: on a fresh profile `showSettings` is absent. The panel is not visible, also because the task has no media and `#left-column` is hidden. With no player, the navigation sits after the task (`#episode-nav`), is not sticky and covers no text; `#episode-nav-side` is not visible.

Layout: "‹ Previous" is at the left edge of the bar, "Next ›" at the right edge, and "Episode 2 of 3" sits above "All episodes" between them.

### TP-EPI-02 · First and last episode [P1 · agent]
Expected: `ep01.txt` and `ep03.txt` show "Episode 1 of 3" and "Episode 3 of 3". The unavailable control ("‹ Previous" on `ep01`, "Next ›" on `ep03`) is a `span.epi-link.discolor` with `aria-disabled="true"`, greyed (`rgb(170, 170, 170)`), with no `href` and no `onclick`. "All episodes" and the other control work.

### TP-EPI-03 · Navigate [P1 · agent]
On `ep02`, click "Next ›".
Expected: the episode loads in place (no full page load), the URL becomes `/?t=/__fx__/ep/ep03.txt` and "Episode three" is shown. "All episodes" opens "Fixture series index" with no episode navigation. Browser Back shows "Episode three" again. Ctrl/⌘-click (or middle click) on "Next ›" opens `/?t=/__fx__/ep/ep03.txt` in a new tab and leaves the current tab on its episode. Tab to "Next ›" and press Enter: the next episode loads.

### TP-EPI-04 · Real series [P2 · device]
With the network, open `/task.html?t=//en/a2/eaw/eaw01.txt` and step through two episodes and the index.
Expected: as in EPI-01 to EPI-03, with the real titles ("Episode 1 of 34"), and no console errors.

### TP-EPI-05 · Navigation placement with a video [P1 · agent]
Open the snapshot task `/task.html?t=/_content/en/a2/eaw/eaw01.txt` (skip if `_content/` is missing).
Expected:
- At 1440×900: `#episode-nav-side` is directly under the video, inside the sticky player card, and stays visible while the transcript scrolls; `#episode-nav` is not displayed. No bar overlays the transcript.
- At 375–390 px: `#episode-nav-side` is not displayed; `#episode-nav` sits after the task (after the practice tips), its links are at least 32 px high, and nothing overlays the transcript.
- Night mode: the links use the night link colour and the card stays dark.
- At 1280 px, drag the column divider (TP-SET-13) to the left edge, so the player column is 240 px: one row shows "‹ Previous", "1 / 34" above "All", and "Next ›", and nothing sticks out of the player card. The "All" link's accessible name is "All episodes".
- Drag to about 400 px: the bar reads "Episode 1 of 34" and "All episodes" again. The full labels return at a column width of 320 px.
- `#episode-nav` on a phone keeps the full labels.

### MENU: menus and footer

### TP-MENU-01 · Top menu content [P0 · agent]
Click ⋮ (`#topMenuBtn`, top right).
Expected: the menu shows, in this order: ×, "🗣 Play lines", "Settings", "Help", a divider, "Home" (`/`), "Tasks" (`/?t`), "Words & phrases" (`/words/`), "Voice games" (`/words/?game=all`), "Shadow reading" (`/words/?shadow-read`), "TTS reader" (`/words/?tts-read`) and "Resources" (`/info/?show=resources`). Tab moves through them in the same order.

### TP-MENU-02 · Close the menu [P1 · agent]
Expected: ×, Escape and a click outside each close the menu.

### TP-MENU-03 · Help [P1 · agent]
⋮ → Help. Expected: the info page `#infopage` opens and starts with "Frequently Asked Questions", then "How can I loop a video or audio using its URL?". × closes it.

### TP-MENU-04 · Play lines and Settings [P1 · agent]
Expected: ⋮ → "🗣 Play lines" opens the line reader on the first line, and ⋮ → Settings opens the top settings (SET-10).

### TP-MENU-05 · Footer [P1 · agent]
Scroll to the footer `#bottomMenu`.
Expected links:
- Activities: "Tasks" `/?t`, "Words and phrases" `/words/`, "Voice games" `/words/?game=all`, "Shadow reading" `/words/?shadow-read`, "Text-to-speech reader" `/words/?tts-read`, "Dictation" `/words/?dictate`, "Radio" `/radio`, "TV channels" `/tv`, "Gap maker" `/gapper`.
- Info: "Home" `/?home`, "Resources" `/info/?show=resources`, "News" `/info/?show=news`, "Help" (opens the Help info page).
- About: "Open license" `/info/?show=copyright`, "Privacy" `/info/?show=privacy-notice`, "Embed in your site" `/demo-embed`, "Contact/Feedback" `/info/?show=feedback`, "Contribute" (opens the "contribute" info page), "GitHub" `https://github.com/xlcalc/audiodrill`.
- Also "Translate this site" with a language select, and the day/night button (THEME-01).

### TP-MENU-06 · Info pages from the footer [P2 · agent]
Click footer "Help" and "Contribute". Expected: each opens `#infopage` with its text, and × closes it. The task underneath is unchanged.

### TP-MENU-07 · Menu button and menu look [P1 · visual]
Day and night, desktop, 375 px and a 700×320 window.
Expected: idle, ⋮ is a small faint mark; hover and keyboard focus show it fully, focus with an outline. At 700 px and less it has a light backing and a tap area of at least 32 px. The menu is a themed card inside the window that scrolls on the short screen.

### TP-MENU-08 · Settings sheet look [P1 · visual]
Open the sheet from ⋮ → Settings and with Ctrl+`,`, day and night.
Expected: the same card and controls as the settings panel, readable labels at night, nothing light at night; the info tips are not cut off.

### KEY: hotkeys

### TP-KEY-01 · Escape [P0 · agent]
Expected: Escape stops playback and the loop (MEDIA-08). It also closes the top settings (SET-10), hides the selection tooltip (WORD-09), closes the line reader (TTS-11) and hides a stuck drop zone.

### TP-KEY-02 · Ctrl+, [P1 · agent]
Same as SET-10.

### TP-KEY-03 · Ctrl+. [P1 · agent]
Same as VOCAB-02.

### TP-KEY-04 · Shift+F11 [P1 · agent]
Same as THEME-02.

### TP-KEY-05 · Shift+← / Shift+→ [P1 · agent]
Same as TTS-02. Then on a fresh `main.txt`, never opening the reader, press Shift+→ and then Shift+←. Expected: it speaks "The cat sat on the mat." and then "Fixture task", with no error. *Known quirk Q8.*

### TP-KEY-06 · Left Ctrl (hold) and right Ctrl/⌘ [P1 · agent]
Same as MEDIA-09.

### TP-KEY-07 · Ctrl/⌘+Shift+E [P1 · agent]
On `main.txt` (header shown), press Ctrl+Shift+E. Expected: the header hides. Press it again: the header shows and the editor opens (as Aa).

### TP-KEY-08 · Enter in the vocabulary field [P1 · agent]
Same as VOCAB-03.

### RESP: layout and touch

### TP-RESP-01 · No horizontal scroll at 375 and 320 px [P0 · agent]
`mobile=True`. Open `/task.html`, `main.txt` and `plain.txt`; then, on `main.txt`, open the settings, Advanced, the top settings, the line reader, the selection tooltip and the editor in turn. At 320 px, open `/task.html` and, if `_content/` exists, `/task.html?t=/_content/en/a2/eaw/eaw02.txt`, and scroll to the end.
Expected: `document.documentElement.scrollWidth` equals the viewport width in every state. The line reader's × is on screen and closes it. At 320 px the episode bar after the task still reads "Episode 2 of 34" and "All episodes".

### TP-RESP-02 · Mobile layout [P1 · agent]
At 375 px on `main.txt`:
- the player is on top at full width (375), with no card around it;
- "Settings" with its chevron is under the player;
- next comes the header row of icons with "Fixture header";
- then the task;
- the ⋮ menu button stays in the top-right corner.
On `plain.txt`, there is no player and no Settings tag.

### TP-RESP-03 · Desktop layout [P1 · agent]
At 1280 px on `main.txt`: the player column is on the left (400 px wide) and the task on the right, with the column divider between them: an 8×44 px outlined pill handle (no fill, muted border, three dots), level with the middle of the window, also after scrolling. The ⋮ button is top right. Settings sit under the player. The player column sits on a light green card (`#player-with-settings`: background `--color-g96-111`, 1px border `--color-g88-333`, 12 px radius) and the task text has a light tint with a 1px border, so the two areas are distinct. Episode navigation placement: EPI-05.

### TP-RESP-04 · Touch targets [P2 · agent]
At 375 px, measure the header icons, the cue ▷ buttons, the gaps, Toggle gaps, and the reader buttons.
Expected: they match the baseline sizes. Today the header icons are about 18×20 px (smaller than the 32 px target in `docs/DESIGN.md`; pre-existing). A change must not make any of them smaller.
Then open the settings. Expected: the language, voice and "Translate to" lists use 16 px text (on desktop they keep 15.2 px). A tap 15 px above or below the centre of the voice test button, the "Advanced settings" title, its chevron and the "Text action" row still hits that control (also 15 px left or right of the voice test button and the chevron), and none of the lists or switches loses taps to them.

### TP-RESP-05 · Reduced motion [P2 · agent]
With `reduced_motion='reduce'`, open the settings, the top settings, the tooltip and the reader. Expected: they open without animated transitions, and nothing flickers.

### TP-RESP-06 · Landscape phone [P1 · agent]
`mobile=True`, 667×375 and 568×320. Open `main.txt` and, if `_content/` exists, `/task.html?t=/_content/en/a2/eaw/eaw02.txt`.
Expected: the fixed video is at most 40% of the window height (150 px and 128 px), "Settings" is right under it, and the task's heading is visible without scrolling. At 375×667 the video is full width and `45vw` high (about 169 px), as in portrait before.

### TP-RESP-07 · Long content on a phone [P1 · agent]
`mobile=True`, 375 px. Open `/task.html?t=/tasklist/shadowing.txt`; then, on a task with text gaps, type a 50-character answer into a gap.
Expected: long links wrap, the gap is no wider than the text column (the answer scrolls inside it), and `scrollWidth` stays 375.

### HEALTH: errors

### TP-HEALTH-01 · No errors on the fixtures [P0 · agent]
Load each fixture (`main`, `plain`, `sections`, `xvars`, `vocab`, `textcloze`, `ep/ep01..03`, `ep/ep-index`) and `/task.html`.
Expected: `t.errors` is empty for each. This covers page errors and console errors other than blocked third-party requests and Google Translate or YouTube noise.

### TP-HEALTH-02 · No errors on repo tasks [P0 · agent]
Load `tasklist/default.txt`, `tasklist/live-radio.txt`, `tasklist/live-tv.txt`, `tasklist/shadowing.txt` and `/task.html?t=/info/task-markup.txt`. Expected: `t.errors` is empty.

### TP-HEALTH-03 · No errors on snapshot tasks [P1 · agent]
When `_content/` exists, load 5 snapshot tasks: one per language folder you find, for example `_content/en/a2/eaw/eaw01.txt`. Expected: no errors apart from the `dir.info` 404 noise. Rendering of all external tasks is `compare-task-renders.py`'s job, not this one.

### TP-HEALTH-04 · No errors while using the page [P0 · agent]
Keep `t.errors` from every case you walked. Expected: no new error compared with the baseline. The only accepted one is TRANS-07 (Q6).

### VISUAL: the look of the page

### TP-VISUAL-04 · Numbered playable lines are rows [P1 · agent]
Any task with lines such as `4. 0:06-0:07 text` or `1. <))text` (for example `eaw01`). Look at the rows, press a speak button, click a word, then play a cue.
Expected: each such line is a `.task-line` with the number and button in their own columns and wrapped text under the text. Numbered lines without a button stay as before. Speaking and word click use only that line's text. The playing cue's row has `task-line-playing`; Escape removes it. No horizontal scroll at 375 px.

### TP-VISUAL-05 · Collapsible titles and overlay [P1 · agent]
On `eaw01` (and the heading title on `live-radio.txt`): click "More advanced vocabulary", "Practice tips" and its sections, and "Text action" in the settings, on the title and on the arrow. Then show "Repeat what you heard".
Expected: title and arrow both open and close the block; the title click speaks nothing; selecting title text does not toggle; hover tints title and arrow as one surface that does not touch the content below. On the start page, "No text handy?" and "How else can I use Audiodrill?" behave the same; its fields and "Start practicing" are themed, and the left and right cards have the same border and radius. The countdown circle is level with the text and the close button is at least 10px from the right edge.

### TP-VISUAL-01 · Screenshot set [P0 · visual]
The script writes the screenshot set to `<out>/shots/` for both servers. It covers desktop and mobile, each in day and night, for these states:
- `default`, `main`, `settings`, `advanced`, `top-settings`, `tooltip`, `overlay` (the line reader), `editor` and `gaps` (Toggle gaps on);
- `episode` (FX-EPISODE `ep02`).
Open each changed/baseline pair side by side.
Expected: no difference except the ones the change intends. Look for moved or missing controls, clipped text, overlaps, broken alignment, wrong colors in night mode, and a missing focus ring. List every unintended difference as a bug, with both screenshot paths.

### TP-VISUAL-02 · Design rules [P1 · visual]
For each changed state, check `docs/DESIGN.md`: Arial and the existing type sizes, the color variables (every color has a night counterpart), transitions under 200 ms, a visible focus, and tap targets. For visible UI changes, also run `.claude/skills/impeccable/scripts/impeccable detect --changed`; new findings in changed lines are bugs.

### TP-VISUAL-03 · States not in the screenshot set [P2 · visual]
Take your own baseline and changed screenshots of:
- the translate tip with a result;
- the look-up page (📖);
- the start page with both blocks open;
- the drop zone;
- a "Playing 1 of 2" message;
- the radio list.
Compare as in VISUAL-01.

## 6. Known quirks

Today's behaviour that is probably a bug. The cases assert it as it is, so a fix shows up as an intended change; the fixing change updates the case. Each quirk is also listed in `docs/KNOWN_ISSUES.md`.

| ID | Quirk | Case |
|---|---|---|
| Q1 | A missing (404) task leaves a spinner in the task area and shows no message. | LOAD-07 |
| Q2 | `?r=N` without `?speed=` is overridden by the default speed factors: repeat count 2, `1, 0.7` (`analyzeXvars` → `adjustSpeeds`). | URL-03 |
| Q3 | Download after New task saves the previous task's source (`gstore.taskParts.sourceText` is not updated). | HDR-08 |
| Q4 | New task does not load the media from its URL field: `analyzeXvars` returns early without `tstore.xvarsBox`. A cue then says "Nothing to play!". | HDR-12 |
| Q5 | "Play muted fragment instead of pausing" sits inside `#pause-box`, so turning it on hides the switch itself and it cannot be turned off. | ADV-12 |
| Q6 | The line reader's 文A button throws "Cannot read properties of null (reading 'appendChild')" and shows nothing. | TRANS-07 |
| Q7 | On the start page, the arrow tips "🗋 icon", "link icon" and "Aa icon" point into the hidden header, so no arrow is visible. | START-08 |
| Q8 | Shift+← / Shift+→ speak lines even when the line reader was never opened or is closed. | KEY-05 |
| Q10 | The practice-tips panels, the selection tooltip and the translate tip stay light in night mode. | THEME-04 |
