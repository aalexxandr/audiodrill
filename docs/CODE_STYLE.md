# Code style

This describes the style the code **already uses**. New code should look like the code around it. No formatter or linter enforces it, so the rules are guidance plus judgment. **Do not reformat code you are not otherwise changing.** In this repo a diff should show only what you meant to change.

## 1. Files and whitespace

- **Line endings: CRLF** in almost every file. A few files use LF; they are listed in `.editorconfig` (`parts/silence-detector.js`, `info/task-markup.txt`, `test/experimental.js`, `game/cloze1e.txt`). Keep each file's existing endings. The project hook `.claude/hooks/keep-crlf.sh` restores CRLF after agent edits. New docs and config files (`*.md`, `*.yaml`, `*.json`, `*.sh`) use LF.
- **Encoding: UTF-8.** Literal emoji and Unicode symbols in the source are normal (`✓ ✕ 🔎 📖 ☼ ☾ ⚙ 🗣 ▶︎`).
- **Indent: 2 spaces** in JS, CSS and HTML. Some lines start with stray tab characters. That is an accident, so don't copy it, and don't "fix" it in lines you are not touching.
- **Line length** has no limit. Logic lines usually run 60-100 characters. Regexes and HTML template strings can be much longer.
- Commented-out code and temporary `console.log` lines often start at **column 0**, so they are easy to spot. Follow this habit for debug lines.

## 2. JavaScript

### Declarations
- Use **`const`** by default and `let` when a variable is reassigned.
- Use **`var` only for globals that other scripts share or reassign**, such as `var player;`, `var widget;` and `var recognition = {}`.
- Always declare loop variables: `for (const key of …)`. Some older code leaks implicit globals such as `for (key of …)` (`index.html:27`). Don't copy that.

### Functions
- **Arrow functions assigned to `const`** are the default. Leave out the parentheses around a single parameter:
  ```js
  const elid = id => document.getElementById(id);
  const sleep = time => new Promise(resolve => setTimeout(resolve, time));
  const vbreakDiv = (h=0.5) => `<div style="height:${h}em"></div>`;
  ```
- Use `function` declarations only where hoisting or a global name is required, e.g. the YouTube API callbacks `onYouTubeIframeAPIReady` and `onPlayerStateChange`, and `googleTranslateElementInit`.
- Default parameters are common: `(txt, msec = 2700)`.
- **Group related code in object-literal namespaces** rather than classes: `gstore` (global, shared), `tstore` (Tasks page), `wrstore` (word-ref), `uiblox` (bottom bar), `dlg`, `youglish`. Add new state and helpers to the matching namespace instead of creating new top-level globals.
- Classes are rare. Use one only for a reusable stateful widget, like `ToggleSwitch` or `PauseExtender`.

### Naming
- Use camelCase for functions and variables. Keep acronyms uppercase: `loadSTT`, `afterTTSStarted`, `loadYTVideoByID`, `fetchDirInfo`.
- Short helper names are part of the house style: `elid`, `qsel`, `setElHTML`, `elAddHTML`, `el`, `txt`, `s`, `e`, `cmd`, `par`, `msec`, `fn`.
- **Command and message strings are SCREAMING_SNAKE**, passed to callbacks: `gCallback('DIR_INFO_LOADED')`, `ttsCallBack('TTS_STARTED')`, `sttCallback('MIC_TURNED_OFF')`.
- New element IDs are kebab-case (`chunk-tooltip-menu`). Some older IDs use camelCase; leave them alone.
- localStorage keys are camelCase (`nightMode`, `speedFactors`). Remember that any new key affects how `/` redirects. See ARCHITECTURE §6.

### Syntax habits
- Use single quotes for JS strings, double quotes for HTML attributes inside them, and template literals for HTML snippets.
- Use semicolons.
- Use strict equality `===` / `!==`. Some older code uses `==`; don't copy it.
- Optional chaining `?.` is fine.
- Use unary `+` to convert to a number, usually with a comment: `+localStorage.getItem(key)`.
- Use K&R braces. **A single-line `if` without braces is common and fine**: `if (!url) return;`.
- Long method chains sometimes have a space before the dot (`txt.trim() .toLowerCase()`). That is an existing quirk; follow the surrounding code.

### DOM and events
- Get elements with the helpers `elid(id)` and `qsel(selector)` (in `parts/audiodrill-task.js`), not with raw `document.getElementById`.
- **Build HTML as template strings** and insert them with `innerHTML`, `setElHTML` or `elAddHTML`. `createElement` is rare.
- Show and hide elements with the `hidden` attribute or the `.hidden` class.
- Events, in order of how often they are used:
  1. inline `onclick="fn()"`, including inside generated HTML strings
  2. `el.onX = …`
  3. `addEventListener`, mainly for document-level and media events

  Match the code around you.
- Hotkeys go through `handleKeyEvent` / `relayKey`.

### Async, IO and errors
- Use `async`/`await`. `.then()` is rare. Use `sleep(ms)` to pace UI work.
- Load text with **`fetchText(url)`**, which wraps `ioRequest` and `getNewURL` and returns `null` when the response is not ok. Don't call `fetch` directly for task content.
- Use `try/catch` around IO and parsing. Log with `console.log`, `console.warn` or `console.error`, and tell the user with `displayMessage(txt)` or `displayAlarmMessage(txt)`. Do not use `alert`.

### Modules
- Don't use ES modules, `import`/`export` or bundling. A new shared file in `parts/` is a classic script that one or more pages include with `<script src>`. Load order matters (see ARCHITECTURE §2).
- Code used by only one page stays in that page's inline `<script>`, next to the related section.

## 3. Comments

- Comments are in **English**. They use the `//comment` form, usually with no space after `//`, often trailing on the same line. Informal abbreviations are fine (`b/c`, `fn`, `e.g.`).
- **Dated change notes** are a convention. Add one when you change behaviour in a non-obvious way:
  `// added 2026-08-13`, `// since 2025-09-07: [[...]] can work for gaps too`, `/* changed 2024-07-12 */`.
- Section banners: `/*   === CLOZE: gaps and DDLs ===    */`, `//=====================================`, `<!-- == PAGE CONTENT == -->`.
- The original author often comments old code out instead of deleting it. **Don't delete existing commented-out code unless the task says so.** For your own changes, delete code outright, because git keeps the history.
- Don't use JSDoc.

## 4. CSS

- **Shared rules** go in `parts/shared.css`. Page-only rules go in the page's inline `<style>` in `<head>`. `shared.css` is linked *after* the inline style, so on equal specificity the shared rules win.
- **Colors that change in night mode must use CSS variables.** Variable names encode the day and night values (`--color-777-eee`, `--color-ddd-555`, `--color-white-darkgray`), and `:root.night-mode` redefines them. See `docs/DESIGN.md`.
- Class names are kebab-case and mostly utilities that encode their value: `.font-90pc`, `.padding-03em`, `.flex-center`, `.rounded`, `.ptr`, `.gray2`, `.hidden`. **Reuse an existing utility before adding a new one.** The misspelling `--btn-lighgray` / `.btn-lighgray` is part of the established names; keep it.
- Both one-line rules (`.ptr {cursor: pointer}`) and multi-line rules are used. Follow the neighbouring rules.
- The main mobile breakpoint is `@media (max-width: 700px)`. Styles are written desktop-first.
- Custom elements carry content markup: `x-gap`, `x-br`, `x-cmd`, `x-p`, `x-small-caps`.

## 5. HTML

- Write attribute values in double quotes. Unquoted values exist (`href=#page-top`) but are not preferred for new code.
- Large structural closing tags carry a comment: `</div> <!-- player-box -->`.
- For new UI, prefer `<button>` over a clickable `<div>`, and give icon-only controls a `title` or `aria-label`.

## 6. Commits

Since December 2026, commits use **Conventional Commits**. The rules (types, scopes, body) are in `CLAUDE.md` → Workflow → Commits, and the `git-commit` skill applies them. Older history uses a terse, prefix-less style (`prepReplay(): logic update`). Leave old messages as they are.

```
fix(player): stop replay after the last speed step

The loop kept replaying at 0.7x after the last configured speed.
It now ends when the repeat count says it should.

Refs: openspec/changes/fix-known-bugs
```

## 7. Don't copy these

| Pattern | Example | Instead |
|---|---|---|
| Implicit global | `for (key of [...])` (`index.html:27`), `parts = s?.split(...)` (`parts/vocab.js`) | `for (const key of …)`, `const parts = …` |
| Wrong variable after rename | `response.status` where the variable is `res` (`index.html:10`) | check the names |
| Shorthand property typo | `const options = { method2 };` (`parts/audiodrill-task.js:2183`) | `{ method: method2 }` |
| Loose equality | `a == b` | `===` |
| Stray tabs | tab-indented lines inside 2-space blocks | spaces |
| Mojibake | `ðŸ˜Š` (`embed.html:343`) | save files as UTF-8 |

Known instances are tracked in `docs/KNOWN_ISSUES.md`. Fix them only in a change that is meant to fix them.
