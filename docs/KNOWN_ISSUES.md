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
