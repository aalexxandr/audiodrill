# Known issues and risks

This list was put together when the project was handed over in December 2026. Don't fix these items in unrelated changes. Each fix should be its own OpenSpec change (see `openspec/changes/fix-known-bugs` and `openspec/changes/remove-dead-files`). Remove an entry once it is fixed. The owner's own TODO list and ideas are in `task-notes.md`.

## Bugs

| # | Where | Problem | Impact |
|---|---|---|---|
| B1 | `index.html:10` | `response.status` is used, but the variable is named `res` | If the short-URL lookup fails, a ReferenceError is thrown instead of the error being logged, so the `?shorturl=` redirect fails silently |
| B2 | `parts/audiodrill-task.js:2183` | `const options = { method2 };` creates a key named `method2` | `fetch` always sends GET. Every non-GET call to `ioRequest(url, 'POST' / 'PUT' …)` is wrong |
| B3 | `index.html:27` | `for (key of [...])` creates an implicit global `key` | Pollutes the global scope; would throw in strict mode |
| B4 | `parts/vocab.js` (`parts = s?.split(…)`), `embed.html` (`for (v of voices)`, `color = …`), `words/index.html` (`docTitles = {…}`) | More implicit globals | Possible name collisions between scripts |
| B5 | `embed.html:343` | Mojibake `ðŸ˜Š` inside a commented-out line | Cosmetic, but would show broken text if the line were re-enabled |
| Q1 | `task.html` task loading (`loadElementFromURL`) | A missing task (HTTP 404) leaves the spinner in the task area and shows no message | The learner sees an endless spinner. Asserted by `TP-LOAD-07` in `docs/TASK_PAGE_TESTS.md` |
| Q2 | `task.html:3687` (`analyzeXvars` → `adjustSpeeds`) | `?r=N` without `?speed=` is overridden by the default speed factors: the repeat count becomes 2 (`1, 0.7`) | `r` alone has no effect. `TP-URL-03` |
| Q3 | `task.html:5177` (`tstore.downloadTask`) | Download after New task saves the previous task's source, because `gstore.taskParts.sourceText` is not updated | The downloaded file is not the task on screen. `TP-HDR-08` |
| Q4 | `task.html:3664-3665` (`analyzeXvars` returns without `tstore.xvarsBox`) | New task does not load the media from its URL field unless folder `dir.info` x-vars apply. A cue then says "Nothing to play!" | A YouTube task made with New task can't be played. `TP-HDR-12` |
| Q5 | `task.html:2629`, `:2656` | "Play muted fragment instead of pausing" sits inside `#pause-box`, which it hides when turned on | Once on, the switch disappears and can't be turned off without a reload. `TP-ADV-12` |
| Q6 | `task.html:5276` (`tstore.transl` → `prepTlangCtrl`) | The line reader's 文A button throws "Cannot read properties of null (reading 'appendChild')" and shows nothing | Sentence translation in the reader doesn't work. `TP-TRANS-07` |
| Q7 | `parts/audiodrill-task.js:1181` (`createTip`) with `tasklist/default.txt` | On the start page, the arrow tips "🗋 icon", "link icon" and "Aa icon" add their arrow inside the header, which is hidden there | The arrows are invisible. `TP-START-08` |
| Q8 | `task.html` `handleKeyEvent` (`elid('tts-sentence-reader') && e.shiftKey`) | Shift+← / Shift+→ speak lines even when the line reader is closed or was never opened | Unexpected speech, for example while selecting text with Shift+arrows. `TP-KEY-05` |
| Q10 | `task.html` chunk tooltip, translate tip (practice tips and dropdowns were restyled on 2026-12-04) | These stay light in night mode | Bright panels in night mode. `TP-THEME-04` |
| Q11 | `tasklist/live-radio.txt` | The two ABC station hosts did not resolve (`ERR_NAME_NOT_RESOLVED`) from the test machine on 2026-12-03 | The first stations in the list may not play. `TP-STREAM-03` |
| Q12 | `parts/audiodrill-task.js` (`googleTranslateElementInit`) | Intermittent `ReferenceError: google is not defined` | Console error; seen on HEAD too (2026-12-04) |
| Q13 | `words/index.html` shadow reading of a series episode (e.g. `eaw02`) | Raw `{txt1}`, `{txt2}` and `{x-view-gaps}` are shown in the text | The learner sees placeholders |
| Q15 | `tasklist/shadowing.txt`, `showTip` in `parts/audiodrill-task.js` | On a phone the arrow of a `<tip ref>` is above the visible screen; targets of a task without media have zero size | The learner doesn't see what the tip points at |
| Q16 | `task.html` (`setVideoSize`), `eaw01` with `video-size=off` | The video column stays visible | The switch has no effect on this task |
| Q17 | `tasklist/shadowing.txt`, tips with `cmd='SHOW_ADV_CTRL'` | The Advanced chevron flips but `#loop-advanced` stays hidden | The tip points at a control that isn't shown |
| Q21 | Vocabulary header, "Vocab Mode" button, night mode | Near-white button with faint text (seen on HEAD, 2026-12-04) | Hard to read |
| Q19 | `.claude/scripts/task-page-regression.py` (`TP-SET-09`) | Flaky on HEAD too: the selected word is sometimes cut short (`Define%20w`), probably by the drag selection (2026-12-04) | A false failure in the pre-check |
| Q22 | `task.html` (`setVideoSize`), non-numeric `?video-size=` (`abc`, `bigger`, `smaller`) | `players.videoWidth` becomes `NaN` and the player column is 137px; seen on HEAD (2026-12-10) | A mistyped link gives a tiny player |
| Q24 | `_content/pl/voa/voa110pl.txt` in the stubbed test browser | Stays on the loading spinner; seen on HEAD (2026-12-10) | Not checked in a real browser |
| Q25 | `_content/en/pronun/e-a-u.txt` on a phone | Dropdowns with very long options are about 1000px wide, so the task box scrolls sideways (on HEAD before 2026-12-10 the whole page did) | Hard to read the options |
| Q26 | `info/task-markup.txt` opened as a task, 375px, collapsed blocks expanded | A 480px iframe makes the task box scroll sideways | Sideways scroll |
| Q28 | `task.html` (`tstore.colSplit.apply`), full-width video | `aria-valuenow` and `aria-valuemax` of the divider read the two-column maximum (904 at 1280px), not the full width; seen on HEAD (2026-12-15) | A screen reader announces a smaller width |
| Q29 | `task.html` full-width video on a touch screen at 1024px | The page is 8px wider than the screen (`scrollWidth` 1032); seen on HEAD (2026-12-15). Probably the 32px touch area (`#col-splitter::before`) that reaches past the right edge | A slight sideways scroll on tablets |
| Q30 | `docs/TASK_PAGE_TESTS.md` TP-RESP-03 | The case says the player card is light green and the column 400px; on HEAD and now the card is white and the column is 414px with its frame (2026-12-15) | Wording of the case, not a page bug |
| Q31 | Task page settings, `ℹ` info point | White on `#99aabb`, contrast 2.38:1; seen on HEAD (2026-12-16) | Hard to read |
| Q32 | Task page, night mode, disabled "‹ Previous" episode link | `#444` on black, contrast 2.16:1 (2026-12-16) | Hard to see, though disabled controls are exempt from the contrast rule |
| Q33 | Task page, translate button labels `文` and `A` | `#777` on white, contrast 4.48:1; seen on HEAD (2026-12-16) | Just under 4.5:1 |

## Risks and fragile spots

- **The landing page redirects when localStorage is set** (`index.html:34`). If any localStorage key exists, `/` redirects to `/task.html`. Adding a new key from any page changes what returning visitors see at `/`.
- **The order of async scripts is not fixed.** On `task.html`, `tts.js`, `stt.js` and `word-ref.js` load with `async`. Code that runs at parse time must not assume they are present.
- **Implicit callback contract.** Shared parts call globals that each page has to define (`gCallback`, `handleSttResult`, `vocabCallback` and others; see ARCHITECTURE §3). If a page is missing one, the error only appears at runtime, on the path that needs it.
- **Duplicated logic.** `task.html` and `words/index.html` each have their own copy of `gCallback`, `vocabCallback`, `handleSttResult`, `loadVoiceList`, `getLangForUrl`, `handleLangSelect` and `refreshTask`. A fix in one copy may also be needed in the other.
- **Firebase RTDB** (`audr-frb-default-rtdb`) is read without authentication (`task.html:~2347`). Check in the Firebase console that the security rules don't allow public writes.
- **A public Google API key is committed** in `unused-task.txt:478`. It is the well-known YouTube InnerTube web key and the file is dead code, but secret scanners will flag it. The file is removed in `remove-dead-files`.
- **`_redirects` uses a splat in the middle of a segment**, in rules like `/voa1*` and `/eaw*`. Check Netlify's actual behaviour with `npx netlify-cli dev` or a deploy preview before editing these rules.
- **Most content is outside the repo**, on drmedia.netlify.app, the xlcalc/blog GitHub repo, Google Docs and Firebase. Changes to the markup parser can break content that this repo cannot show you. Test against real external tasks, for example the links in `tasklist/default.txt`.
- **Files that look unused may be linked from outside.** Files in `game/`, `tasklist/` and `go/` can be loaded by URL from drmedia content or from links on other sites. Grepping this repo does not prove a file is unused.
- **YouTube subtitles stopped loading in November 2021** (`task-notes.md`). Features that depended on them are dormant.

## Dead or duplicate files (candidates for `remove-dead-files`)

| File | Evidence |
|---|---|
| `test/test show transl - Copy.html`, `- Copy (2).html`, `- Copy (3).html` | Unreferenced copies of manual test pages. `- Copy.html` and `- Copy (2).html` are byte-identical |
| `tasklist/default - Copy.txt`, `tasklist/default - Copy (2).txt`, `tasklist/live-tv - Copy.txt` | Stale copies of live task lists. Unreferenced |
| `unused-task.txt` | Parked code: a whiteboard draft, Firebase banks, a YouTube transcript fetcher. Contains the API key mentioned above |
| `game/games.zip` | A 2020 archive of game files that also exist unpacked |
| `embed-demo.html` | An older embed demo, superseded by `demo-embed.html`. Unlinked |
| `go/tv.html` | Duplicates the `/tv` rule in `_redirects`. It may be linked from outside, so check first |
| `game/cloze1e.txt`, `game/sounds-*.txt` | No internal references, but they may be loaded by URL from external content. **Probably keep them** |
| `changes.txt` | An old 2020-2023 changelog. Keep it as history, or move it to `docs/`. Don't delete it without the owner's approval |
| Word-list code at `task.html:2813-2875` and the empty `type="module"` block at `task.html:1059` | Marked unused. Removing them is a code change, so it belongs in a separate change |
