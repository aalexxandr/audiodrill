---
name: verify-in-browser
description: Verify an Audiodrill change in a real browser. Serves the static site locally with no install, opens each affected page by its direct URL, and checks desktop and mobile (≤700px) widths, day and night mode, and the console. Use it after any HTML, CSS or JS change, at the end of /opsx:apply, and whenever asked to "check it in the browser" or "see if it works".
---

# Verify in browser

Audiodrill has no automated tests, so checking pages in a real browser is how you know a change works. This is the checklist that the **`qa-tester` agent** follows. In the definition of done (see CLAUDE.md), run qa-tester instead of doing these checks yourself. Use this skill directly only for quick manual checks while you are working.

## 1. Serve the site

```sh
python3 -m http.server 8000   # from the repo root, run in the background
```

The Python server does **not** apply `_redirects` or `404.html`. Open pages by their direct URLs. Only when the change touches `_redirects`, `404.html` or the routing in `index.html`, run `npx netlify-cli dev` ad hoc (never add it to the repo) or ask the user for a Netlify deploy preview.

## 2. Choose the pages

List every page that loads a touched file (see `docs/ARCHITECTURE.md` §2):

| Touched | Pages to open |
|---|---|
| `task.html` | `http://localhost:8000/task.html?t=/tasklist/default.txt`, plus a task that uses the feature you changed |
| `words/index.html` | `/words/`, `/words/?w=example`, and `/words/?game=1&url=/game/verbs-1.txt` for games |
| `embed.html` | `/embed.html?game=1&url=/game/verbs-1.txt` |
| `info/` | `/info/?show=help`, `/info/?show=task-markup` |
| `index.html` | `/index.html?home` (`?home` stops the localStorage redirect) |
| `parts/audiodrill-task.js`, `parts/shared.css` | **all** of the above |
| `parts/bottom-bar.js` | task, words, info, demo-embed |
| `parts/tts.js`, `parts/stt.js` | task, words, embed |
| markup parser, task loading or setup, CSS that task content uses | `/task.html?t=/info/task-markup.txt` (click each format button to reveal its rendered example), plus **every task in `_content/`** through `.claude/scripts/compare-task-renders.py` (see CLAUDE.md, "Task rendering changes"). A quick manual look at a single task is not enough for the definition of done |
| media / player | `/task.html?t=/tasklist/live-radio.txt` and a YouTube task from `tasklist/default.txt` |
| anything the Task page loads (`task.html`, its `parts/*.js` and `parts/shared.css`, `tasklist/default.txt`, `live-radio.txt`, `live-tv.txt`), or `docs/TASK_PAGE_TESTS.md` / `.claude/scripts/task-page-regression.py` | `docs/TASK_PAGE_TESTS.md` as its section 1 says: script pre-check, then every case of the affected areas in the browser. The whole catalog only when the user asks. See CLAUDE.md, "Task page changes" |

## 3. Check each page

Use whichever browser tool you have: the gstack `browse` skill (headless, fast), `claude-in-chrome`, or the built-in browser.

1. **Desktop** at about 1280px wide. The page loads, the feature works, and nothing nearby looks broken.
2. **Mobile** at 375px wide. The layout stacks correctly, nothing overflows, and the control can be reached by tapping. Hover-only UI needs a tap alternative.
3. **Night mode.** Append `&nightmode=1` (or `?nightmode=1`). Check that colors are readable and that nothing shows white-on-white or black-on-black.
4. **Console.** Note any errors that the change introduced. Errors that existed before the change are not failures: third-party noise (Google Translate, YouTube) and a `404` for `<folder>/dir.info`, which is an expected probe for folders that have no `dir.info`. Compare with `git stash` if in doubt.
5. **Interaction.** Use the feature itself: click, type, play, use hotkeys. Remember that Web Speech (TTS/STT) and autoplay may need a user gesture, and STT needs mic permission. Say so plainly if something can't be checked headless.
6. Take screenshots of desktop and mobile views and attach them in the report.

## 4. Report

For each page, report: URL, desktop ✓/✗, mobile ✓/✗, night ✓/✗, new console errors, and notes. Report anything you could not verify, for example mic input or live streams, as **not verified**, never as passed. Stop the server when you are done.
