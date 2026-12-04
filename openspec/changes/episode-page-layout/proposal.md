# Proposal

## Why

A design critique of the English at Work episode pages (`/eaw01` and its series) scored the Task page 21/36. It found three P1 problems:
- the settings panel opens on every episode, and the learner's choice to close it is ignored;
- the video is a 400px thumbnail next to a 900px text column;
- the page does not read as two work areas.

The episode navigation is a sticky strip that covers transcript text, sits apart from the video and does not say which episode you are on. The owner asked for a refinement of this page along these lines. The critique snapshot is in `.impeccable/critique/2026-12-03T17-41-40Z__task-html.md`.

## What Changes

- **Settings panel respects the learner.** The `show-settings` task option still opens the panel on a first visit. Once the learner has closed the panel, it stays closed on every later task, including other episodes whose `dir.info` sets `show-settings`. Closing the panel now stores `showSettings` = `0` instead of removing the key.
- **Video sizing.** `video-size` given in percent (e.g. `video-size=50%` in `dir.info`) is capped so the video is never taller than about 55% of the window. The capped height keeps the sticky player from pushing the transcript off screen at 1280×800. The video resizer gets a third control, "half", which sets the video to 50%.
- **Two work areas.** The player column, which holds the video, the episode navigation and the settings, gets a quiet card surface in the brand green (hue 150). The task box tint becomes visible, and every new color has a night-mode pair. Refinement only: no new palette, font or component style.
- **Episode navigation, rebuilt.**
  - It now reads "‹ Previous · Episode 2 of 34 · Next ›" plus "All episodes" instead of "Browse tasks: ➪ index ➪".
  - The controls are real links, so they work from the keyboard, with middle-click and in a new tab, and still load in place on a plain click.
  - On desktop, when the player column is shown, the navigation sits under the video inside the sticky player block.
  - On phones (≤700px), or when there is no player, it sits at the end of the task as a normal block instead of a sticky strip over the text.
  - The words page (`words/index.html`) uses the same `getEpisodeNavigation` and gets the same labels and links there.
- **Playing cue is visible.** While a cue plays, its ▷ button gets a brand-green fill, in addition to today's ▷→‖ glyph change.
- **Content change, made by the owner on drmedia (not in this repo):** in `en/a2/eaw/dir.info`, drop `show-settings` and set `video-size=50%`. The same can be applied to the other series that use `show-settings` or `video-size=0`: `flatmates`, `peppa`, `pronun` and others.

## Capabilities

### New Capabilities
None.

### Modified Capabilities
- `ui-settings`: these requirements change:
  - settings-panel visibility now respects the learner's close over the `show-settings` option;
  - new requirement for the video size and the two-area layout of the Tasks page.
- `task-loading`: the episode navigation requirement now defines the label, the position counter, links and placement.
- `media-player`: new requirement that the playing cue is visibly marked.

## Impact

- **Files:**
  - `task.html`: CSS for the player card, task tint and episode nav; the `showSettings` and `hideSettings` startup logic; `setVideoSize` and the resizer; `episodeBar`; `markCuePlaying`.
  - `parts/audiodrill-task.js`: `getEpisodeNavigation`, plus a small click helper for episode links.
  - `parts/shared.css`: new color variables (day and night pair) and the playing-cue style.
  - `words/index.html`: only through the shared `getEpisodeNavigation`; its `.epi-nav-bar` CSS stays.
- **Shared files touched:**
  - `parts/audiodrill-task.js` is loaded by `task.html`, `words/index.html`, `embed.html`, `demo-embed.html` and `info/index.html`. Only `task.html` and `words/index.html` call `getEpisodeNavigation`.
  - `parts/shared.css` is loaded by the same pages plus `index.html`. The new variables and the new class are additive; no existing selector changes.
- **This is a task rendering change**: it touches task CSS and the cue style. qa-tester runs `compare-task-renders.py` on every snapshot task. The expected differences are the task box tint, the player card, the episode nav, and the visual state of the playing cue.
- **This is a Task page change**: the affected catalog areas are SET, PERSIST, EPI, RESP, THEME, VISUAL, LOAD and MEDIA. These cases change on purpose and are updated in this change:
  - TP-SET-01: closing stores `showSettings` = `0`;
  - TP-SET-13: the resizer has a third control;
  - TP-EPI-01, TP-EPI-02, TP-EPI-03: new label, links, placement and a disabled state without a link;
  - TP-RESP-02, TP-RESP-03: placement of the nav, and the player card;
  - TP-VISUAL-01: expected screenshot differences;
  - TP-LOAD-12, TP-EPI-04: wording for the real series.
- **No new dependency, CDN, font or library.** CSS and vanilla JS only.

## Out of scope

- Editing external content. The `dir.info` changes on drmedia are the owner's.
- Other critique findings, for a later pass:
  - F4: tap and keyboard alternative to the hover-only resizer, except the added "half" control, which is still in the hover overlay;
  - F10: label for the gaps switch;
  - F11: explaining TTS versus original audio;
  - F12 and F19: night-mode and muted-gray contrast;
  - F13: duplicate Settings closers;
  - F14 to F18: the external-link glyph, the help hint, focus on hidden controls, list semantics, and side padding at 1280.
- Highlighting the whole playing line. Lines are not elements today, so it would need a parser change.
- Episode hotkeys, an episode list with titles, and any change to how `dir.info` is parsed.
- A new default for legacy `video-size=0` in code.
