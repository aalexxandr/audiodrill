---
name: task-markup
description: Add, change or debug Audiodrill task markup (the Markdown-like syntax in task, tasklist and info .txt files, such as [[gaps]], <))TTS, {{audio:}}, <x-vars>, :section:) or the voice-game format (:say:/:accept: in game/*.txt). Use it when a change touches the markup parser (parseTaskText, highlightText, makeTestForm, taskTextHandler, analyzeXvars, parseGrammarGame), or when writing or fixing content files.
---

# Task markup

Read `docs/CONTENT_FORMATS.md` first. It describes the syntax, `<x-vars>`, `dir.info`, the game format and the parser pipeline with file:line references.

## Changing the parser

1. **Find the stage that already handles similar syntax** and extend it. Don't add a new pass.
   - Inline formatting, links, TTS buttons, `{{…}}`: `highlightText` (`parts/audiodrill-task.js`), a chain of regexes where **order matters**. Insert the new rule next to its closest relative, and check that it does not consume syntax a later rule expects (for example `[[…]]`, `[…](…)`, `<))`).
   - Gaps and dropdowns: `makeTestForm` and the cloze section in `task.html`.
   - Media, time cues, `<cue>`: `processTaskMedia` / `processTimeStamps` (`task.html`).
   - Task-level options: `<x-vars>` → `analyzeXvars` (`task.html`). Read the value with `getUrlKey('name') || getV('name')`, so that the URL can override it.
   - `:lang:`, `:section:`, paired lines: `taskTextHandler` / `gstore.taskParts` (`task.html`).
   - Games: `parseGrammarGame` (`parts/grammar-game.js`).
2. **Stay backward compatible.** Thousands of existing tasks live outside the repo, on drmedia.netlify.app and in GitHub blog content. New syntax must not change how existing text renders. In particular, avoid giving new meaning to characters common in prose, such as `*`, `~`, `=`, `^`, `[`, `{` or `|`. If there is any risk, require a distinctive marker.
3. `parts/audiodrill-task.js` is loaded on every page. A parser change affects task, words, embed and info pages. Check each of them.
4. Follow `docs/CODE_STYLE.md`. Add a dated comment for new syntax, e.g. `// added 2026-12-02: {{foo: …}} embeds …`.

## Documenting

- Add the construct to **`info/task-markup.txt`**, the user-facing reference. Follow the existing pattern: a `[name](btn: formatTip('name'))` button in the top list, plus a hidden `<div id="format-name">` with escaped syntax in `<x-copy>` and a rendered example. Note that this file uses **LF** line endings.
- Update the syntax table in `docs/CONTENT_FORMATS.md`.
- If the change has an OpenSpec change, update the `task-markup` capability spec delta.

## Testing

1. Create a scratch sample, e.g. `tasklist/_markup-test.txt`. **Delete it before committing.** Include:
   - the new construct, used normally and at edge cases (start or end of line, next to punctuation, inside a heading, twice on one line)
   - neighbouring constructs that could clash with it
   - plain prose containing the special characters
2. Open `http://localhost:8000/task.html?t=/tasklist/_markup-test.txt` with the `verify-in-browser` skill.
3. Also open `/task.html?t=/info/task-markup.txt` and click through its format buttons (each one reveals a rendered example).
4. **Check that every existing task renders the same as before.** A parser change counts as a task rendering change (see CLAUDE.md, "Task rendering changes"). Make sure the snapshot `_content/` exists (if not, run `python3 -I .claude/scripts/fetch-content.py`). When you hand the change to qa-tester, list the differences you expect. qa-tester runs `.claude/scripts/compare-task-renders.py` on all snapshot tasks, and any difference you did not list fails the change. While you work, you can run the script yourself on part of the snapshot with `--only <path part>`. Its usage is in the script's header.
5. For games: `/words/?game=1&url=/game/verbs-1.txt` and the embed page.
