# Content formats

Audiodrill content is plain text. The browser fetches it and turns it into HTML at runtime, with no build step. There are three formats: **task markup** (tasks, task lists, info pages), **`dir.info`** (per-folder metadata) and the **game format** (voice games).

## 1. Task markup

**User-facing reference:** `info/task-markup.txt` (shown at `/info/?show=task-markup`). It is itself written in task markup. If you change the syntax, update this file in the same change.

A task file is a mix of a Markdown-like dialect, raw HTML and custom tags. Line breaks are significant: newlines become line breaks.

### Syntax summary

| Construct | Syntax |
|---|---|
| Bold, italic, monospace, small caps, highlight | `*bold*`, `~italic~`, `` `mono` ``, `^^small caps^^`, `==highlight==` |
| Heading | `#` … `######` followed by a space, with blank lines around it |
| Collapsible block | `Heading {{{` … `}}}` |
| Link | `[text](URL)`, `<https://…>` |
| Button running JS | `[text](btn: jsCode())` |
| Live stream entry | `[Channel](stream: <ytId> web: <url>)` (`tasklist/live-tv.txt`) |
| Other link targets | `(color: x)`, `(say: …)`, `(lang: fr-FR)` |
| Gap | `[[answer]]`, `[[answer => hint]]` |
| Dropdown | `[[opt1|**correct|opt3]]` |
| TTS sentence | `<))Sentence…` reads up to the end of the sentence |
| TTS word/phrase | `<))[word]`, `<))[mot](lang: fr-FR)` |
| Hidden-text TTS | `<)[text]` (play button only) |
| Media | `{{audio: URL}}`, `{{video: URL}}`, `{{img: URL left|center|right}}` |
| Tip | `{{tip|text}}`, `<tip ref=…>` |
| Speaker label | a short line ending in `name: ` becomes an italic speaker label |
| Language | `:lang:xx` |
| Language sections | `:section: <lang>` splits the text. A token of 2-3 characters, or `pinyin`, counts as a language (`gstore.taskParts`, `task.html:~5724`) |
| Per-folder text | `{txtN}` is replaced from the folder's `dir.info` |
| Constants | `${gstore.x}` |
| Controls | `{x-speed-ctrl}`, `{x-voice-ctrl}`, `{x-rec-ctrl}`, `{x-view-gaps}`, `{x-transl}`, `{x-tts-read}`, `{x-vocab}`, `{x-cmd …}` |
| Custom tags | `<task>`, `<cue>`, `<pcue>`, `<startmedia>`, `<x-audio>`, `<x-video>`, `<color>`, `<bcolor>`, `<x-p>`, `<x-copy>`, `<x-switch>`, `<Q>` (FAQ entry) |

### `<x-vars>`: task options

`<x-vars attr=value …>` near the top of a task sets options. `analyzeXvars` (`task.html:3661`) reads them, and many of them can be overridden by a URL parameter of the same name.
Attributes read today: `lang`, `r`, `speed`, `ttsloop`, `post-rec`, `video-size`, `task-title`, `task-icons`, `mark`, `mark-hue`, `doc-title`, `player-title`, `yt-id`, `audio`, `video`, `startmedia`, `timecodes`, `font-size`, `font-scale`, `max-width`, `style`, `parent-style`, `embedded-style`, `text-cloze`, `show-settings`, `hide-settings`, `no-practice-tips`.
`show-settings` is still accepted but no longer opens the settings panel: it opens on load only if the learner left it open (`localStorage.showSettings` = `1`). `hide-settings` closes the panel for that task without changing the stored choice. `video-size` takes pixels, legacy `0`/`1`/`2` (400/640/800 px), `min`, `max`, `hide`, or a percentage such as `50%`; a percentage is capped so the video is no taller than 55% of the window.

### Parser pipeline

When you add or change a construct, put it in the stage that already handles similar syntax.

1. `parseTaskText(sourceText, saveTask)` (`parts/audiodrill-task.js:366`) is the entry point.
   - `processTaskMedia` (`task.html:~3441`): media tags and time cues.
   - `applyDirInfo` (`parts/audiodrill-task.js:~425`): `{txtN}`.
   - Tag replacements, then `parseXswitch`.
   - `parseTextFile` (`~:327`): color and tip tags. It strips `<script>`/`<style>` and converts newlines.
   - `makeTestForm` (`task.html:1140`): gaps and dropdowns, the cloze system.
   - `parseXTag` (`~:460`): `{x-…}` controls.
2. `highlightText(txt)` (`parts/audiodrill-task.js:1849`) is the inline-markup regex chain: bold, italic, links, TTS buttons, `{{…}}`. Its helpers are `expandBtn`, `expandWithKey`, `ttsLineBtn`, `ttsBtn`, `expandLink` and `expandDblBraces`. **The order of the regexes matters.**
3. `taskTextHandler(txt)` (`task.html:4069`) handles `:lang:`, vocab, paired lines (`handlePairedLines`) and `<x-vars>` extraction (`extractXvars`, `addXvars`), then `analyzeXvars`.
4. `afterTaskLoaded` (`task.html:4208`) sets up the rendered task.

Other loaders: `loadElementFromURL` (`:143`) and `loadElementWithText` (`:212`). Base64-encoded tasks are decoded by `decodedText` (`:36`).

### Where task files come from
- `?t=/tasklist/x.txt` loads a file from this repo.
- `?t=//en/…` loads from `https://drmedia.netlify.app/en/…` (most content).
- `s2://` loads from `raw.githubusercontent.com/xlcalc/blog/main/`.
- `?t=gdoc:<id>` loads an exported Google Doc.
- `?u=<key>` looks up a Firebase directory.

See `docs/ARCHITECTURE.md` §7.

## 2. `tasklist/*.txt`

These are ordinary task-markup files; there is no separate list format. `default.txt` is the default Tasks start page. `live-tv.txt` and `live-radio.txt` are channel lists grouped by language, written with `(stream: …)` links. `demo1.txt` and `demo2.txt` back `demo-embed.html`. `shadowing.txt` is linked from content. The `* - Copy*.txt` files are stale (see `docs/KNOWN_ISSUES.md`).

## 3. `info/*.txt`

These are task markup with a lot of HTML. `help.txt` uses `<Q>` FAQ entries, and `news.txt` has dated entries. There are localized variants such as `omnie-pl.txt` and `omnie-ru.txt`. `info/index.html` serves them as `/info/?show=<name>`.

## 4. `dir.info`

`dir.info` is an optional per-folder metadata file that sits next to the task files (usually on drmedia, not in this repo). `fetchDirInfo` (`parts/audiodrill-task.js:2200`) fetches it, and `getDirInfoKey(key)` (`~:2306`) reads it line by line with `key: value` lookups.

| Key | Meaning |
|---|---|
| `x-vars:` | default `<x-vars>` for the folder |
| `index-file:` | the folder's index task (it has no episode navigation) |
| `first-episode:`, `last-episode:`, `episode-list:` | enable prev/next episode navigation |
| `txtN` values | substituted for `{txtN}` in tasks |

## 5. Game format (`game/*.txt`)

Voice games run on `/words/?game=1&url=…`, `/g/<path>` or `embed.html`. The parser is `parseGrammarGame(text, param)` (`parts/grammar-game.js:77`). Records are line-based `:tag:` lines, and each task ends with a line containing only `::`.

```
:title:Irregular Verbs
:keylist: beat, bite, break

:say: Put the verb "bite" in the right tense:
:write:How to stop getting (bite) by mosquitoes?
:accept:How to stop getting bitten by mosquitoes?|How to stop getting bitten by mosquitos?
:show:How to stop getting bitten by mosquito(e)s?
:error: bit | bite| biting => Remember. bite. bit. bitten.
::
```

- **Global tags:** `:title:`, `:keylist:`, `:gametype:` (e.g. `sound-alikes`), `:intro:`, `:outro:`, `:lang:`, `:lang2:`, `:noecho:`, `:target:`, and the flag `:norandom:`, which keeps the task order. Template variables use `${…}`.
- **Per-task tags:**
  - `:say:` is the spoken prompt. Use `|` between alternatives. A trailing `|` sets an empty second part.
  - `:write:` is the text shown to the player.
  - `:accept:` lists accepted answers separated by `|`.
  - `:show:` is the answer to display.
  - `:error: wrong1 | wrong2 => tip` maps wrong answers to a spoken tip.
- `/* */` and `[[…]]` are removed when answers are compared (`grammar-game.js:~1059-1088`).
- The game input can also be Base64 (`decodedText`).
