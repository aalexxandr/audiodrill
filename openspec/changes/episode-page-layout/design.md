# Design

## Context

See proposal.md, Why. The current code that shapes the approach:

- **Settings visibility.**
  - On load, `task.html:2984` opens the panel when `localStorage.showSettings` is truthy.
  - Then `afterTaskLoaded` (`task.html:3717`) calls `showSettings()` for the `show-settings` x-var unconditionally.
  - `hideSettings()` (`task.html:3782`) removes the key, so "closed by the learner" and "never chosen" look the same.
- **Video size.**
  - `setVideoSize(cmd)` (`task.html:3305`) maps legacy `0/1/2` to 400/640/800 and `N%` to N% of `getMaxVideoWidth()`, which is `min(body width, innerHeight·16/9)`. It clamps to `[minWidth, maxWidth]`.
  - At `maxWidth`, `setLeftColWidth` switches to a full-bleed black "theatre" look (`task.html:3240-3247`).
  - The hover overlay `#video-resize` holds two boxes, built by `initVideoResizer` (`task.html:3350`).
- **Episode navigation.**
  - `getEpisodeNavigation(dirInfo, url)` (`parts/audiodrill-task.js:2322`) returns `<div id="episode-nav-bar">Browse tasks: …</div>`, with `<div onclick="changeEpisode(key, href)">` buttons.
  - `task.html` injects it into `#episode-nav`, a sticky `.bottom-control` at the end of the right column (`task.html:2761`), through `episodeBar` (`task.html:2444`).
  - `words/index.html:1588` concatenates the same HTML into its own bar and defines its own `changeEpisode`.
  - `changeEpisodeUrl` and `prevNextEpisodeUrl` already compute neighbor URLs from `first-episode:`/`last-episode:` or `episode-list:`.
- **Playing cue.** `markCuePlaying(cue, cmd)` (`task.html:2109`) swaps the `play-triangle` class for the inner `play-pause` span. The cue buttons are `.cue-button.grayish` (`#7799bb`).
- **Night mode.** `[data-themeable]` elements get `.night-mode`, which forces `background: #000 !important` (`parts/shared.css:91`). `#transcriptText` is themeable; `#player-with-settings` is not.

## Goals / Non-Goals

**Goals**
- Every change is a refinement in the existing language (DESIGN.md): Arial, hue-150 surfaces, the existing link colour, and a 6px radius.
- One source of truth for the episode nav HTML, shared by both pages.
- No change to the task markup parser or to `dir.info` parsing.

**Non-Goals**
- Restyling the settings panel itself.
- Changing the mobile fixed-player layout, beyond where the nav sits.
- Changing the "theatre" max mode.

## Decisions

### D1. Settings: store an explicit "closed"
`hideSettings()` stores `showSettings` = `'0'` instead of removing the key. `showSettings()` still stores `'1'`.
- **Startup (`task.html:2984`):** open only when the value is `'1'`, because `'0'` is a truthy string.
- **x-var (`task.html:3717`):** `show-settings` opens the panel only when the stored value is not `'0'`.
- `hide-settings` still closes the panel, but no longer touches the stored value (before, it removed the key). A task option must not record a "closed by the learner" choice.

*Alternative rejected:* a new key such as `settingsClosedByUser`. It adds a second key that must stay in sync with the first; one tri-state key (`null` / `'1'` / `'0'`) is simpler.

*Compatibility:* learners who already closed the panel have no key, so they see it once more on a `show-settings` series. After they close it again it stays closed. This is acceptable.

### D2. Percent sizes get a height cap
In `setVideoSize`, after a `%` value has been converted to pixels, clamp `width ≤ round(innerHeight · 0.55 · 16/9)`. The cap applies only to the percent path and to the new `half` command. `max`, `bigger`, pixel values and legacy values keep today's behaviour, so the theatre mode still works.

### D3. The "half" resizer control
Add `'half'` as a third command, handled as `'50%'` (it goes through D2).

`initVideoResizer` builds three boxes in the order smaller, half, bigger:
- the middle box is sized between the other two. The overlay container grows from 80px to 108px so that the three boxes don't shrink; the step boxes keep their old 20px and 32px widths, now written as 18.5% and 29.6%, and the half box is 24% wide (about 26px) and 57% tall;
- its tooltip is `'Half\00A0the\00A0page'`, in the same `:before` pattern as `Smaller size` and `Bigger size`.

`vctrl` indexing is updated so the two step boxes still disable at the limits. The half box is never disabled.

### D4. Two copies of the episode nav, one visible
`episodeBar.show()` writes the same HTML into two containers:
- `#episode-nav`, which stays at the end of the right column but becomes a normal block. It drops `.bottom-control`, so it is no longer sticky, blurred or overlaying the text.
- A new `#episode-nav-side`, inside `#player-with-settings` directly after the player box and before the Settings tag. It is therefore part of the existing sticky block.

CSS decides which copy shows:
- `#episode-nav-side` is hidden at ≤700px;
- at >700px, `#episode-nav` is hidden when the left column is visible: `.row:has(#left-column:not([hidden])) #episode-nav {display:none}`. `:has` is already used at `task.html:711`.

`getEpisodeNavigation` stops emitting `id="episode-nav-bar"`, so the two copies do not share an id. The words page's CSS targets `.epi-nav-bar`, which stays.

*Alternative rejected:* moving one node with JS on resize. It needs a resize listener and has edge cases on rotation; CSS-only switching is simpler and more robust.

### D5. Nav markup: links with an in-place click
Enabled controls become `<a class="epi-link" href="${key}${href}" onclick="return episodeLinkClick(event, '${key}', '${href}')">`.

`episodeLinkClick` goes in `parts/audiodrill-task.js`, next to `getEpisodeNavigation`:
- with a modifier key or a non-primary button, it returns `true`, so the browser opens the link normally;
- otherwise it calls the page's `changeEpisode(key, href)` and returns `false`.

Both pages already define `changeEpisode`, so their behaviour is unchanged. Disabled controls become `<span class="epi-link discolor" aria-disabled="true">` with no href.

### D6. Nav content and the position counter
The new function `getEpisodePosition(url)` in `parts/audiodrill-task.js` works as follows:
- With `episode-list:`, it returns the 1-based index of the current file in the list and the list length.
- With `first-episode:`/`last-episode:`, it takes the number embedded in the current file name, matched the same way `changeEpisodeUrl` matches it. It returns `N - first + 1` and `last - first + 1`.
- If neither can be derived, it returns nothing, and the counter is omitted.

The bar layout is: `‹ Previous` · `Episode N of M` · `Next ›`, then `All episodes` (only with `index-file:`). It goes on one line under a 400px+ video. Below about 360px of available width it wraps to two lines, with "All episodes" on the second.

### D7. Two work areas, using existing hue-150 surfaces
New variables go in `parts/shared.css`, in both `:root` and `:root.night-mode`, named after their value pair as DESIGN.md asks:
- `--color-g96-111`: card background, day `hsl(150, 35%, 96%)`, night `#111`.
- `--color-g88-333`: card border, day `hsl(150, 25%, 88%)`, night `#333`.

  These are the final values, tuned in the polish pass. The first draft, 97%/91%, was too faint to read as a separate area.

How they are applied:
- **Player card.** At >700px, `#player-with-settings` gets `background: var(--color-g96-111); border: 1px solid var(--color-g88-333); border-radius: 6px; padding: 6px`. The width calculation in `setLeftColWidth` sets the element's width to the video width, so the card uses `box-sizing: content-box` and the video keeps its exact pixel width.
- **Task tint.** `.task-body` goes from `hsl(150, 40%, 99%)` to `hsl(150, 40%, 98.5%)`, with a `1px solid hsl(150, 30%, 94%)` border on `#transcriptText` only. It stays lighter than the player card, so the two areas differ: the media side is more tinted, the text side is calmer.
- **Night.** Both areas are already forced dark: `#transcriptText` through `.night-mode` (#000), and the card through the variables (#111 with a #333 border).

The final lightness values are tuned in the polish pass against screenshots. The contrast floor for text on these surfaces stays above today's, since DarkSlateGray on 97% lightness is about 8.4:1.

### D8. Playing cue fill
In `markCuePlaying`, add or remove the class `cue-playing` on the cue button together with the existing class swap. Then `.cue-playing { background: hsl(150, 70%, 37%); color: #fff !important; border-radius: 4px }`. `!important` is needed because `.grayish` uses `!important`. This reuses the strong-button green from `#saveVocabBtn`. Night uses `hsl(150, 50%, 28%)` through `:root.night-mode`, as the variable `--color-g37-g28`.

## UI/UX

Based on the impeccable critique (the report is in `.impeccable/critique/2026-12-03T17-41-40Z__task-html.md`; `shape` was not run as a separate step), with emil-design-eng for interactions and humanizer for copy. Mode: Operate. It is a refinement of DESIGN.md.

**Decisions and where they go**
- **Settings collapsed after the first close:** `task.html:2984, 3717, 3777-3786` (D1).
- **Half-page video with a height cap and a "half" control:** `task.html:3305-3360` and CSS at `:410-459` (D2, D3).
- **Episode nav under the video on desktop, at the end of the task on phones:** `task.html:1029-1040` (new container), `:552-583` (CSS), `:2444` (`episodeBar`), and `parts/audiodrill-task.js:2322-2358` (D4-D6).
- **Two work areas:** `parts/shared.css` `:root`, `task.html:182` (`#player-with-settings`) and `:229` (`.task-body`) (D7).
- **Playing cue fill:** `task.html:2109`, plus CSS (D8).

**Reused classes and variables:** `.discolor`, `--a-color`/`--ah-color` for link text, `--color-overlay-s`/`--color-overlay-m` for hover and press backgrounds, the `.plain-button` press pattern (a 0.7px shift), `.rounded`, `.video-size` and its `:before` tooltip pattern, and the `#saveVocabBtn` green.

**Copy** (humanizer, Audiodrill voice)
- Nav: `‹ Previous`, `Episode 2 of 34`, `Next ›`, `All episodes`.
- `title`s: "Previous episode", "Next episode", "List of all episodes".
- Resizer: "Half the page", next to the existing "Smaller size" and "Bigger size".
- "Browse tasks:" is removed.

**States**

| Element | Default | Hover | Focus | Active (press) | Disabled | Loading / empty / error |
|---|---|---|---|---|---|---|
| Nav link | `--a-color` text, no underline, 4px 6px padding, 4px radius | background `--color-overlay-s`, 120ms `ease` on `background-color` only; gated by `@media (hover: hover)` | the global focus ring (`outline-color: var(--a-color)`), kept visible | background `--color-overlay-m`, `translateY(0.7px)`, instant on press (no transition on transform) | `.discolor` (#aaa); not focusable, no pointer, `aria-disabled` | the nav is hidden until `DIR_INFO_LOADED`, as today. With no counter, only the links show. On the index file, no nav |
| Counter "Episode N of M" | `--color-text` (changed in polish: `--dark-gray2` was 4.16:1 on the card) | n/a | n/a | n/a | n/a | omitted when it cannot be derived |
| Cue ▷ while playing | today's ▷→‖ glyph swap, plus a green fill and white glyph | unchanged | unchanged | unchanged | n/a | the fill is removed on stop or when another cue starts |
| Resizer "half" | same box style as the step boxes | border `#fff`, tooltip "Half the page" | n/a (the overlay is hover-only, as today; F4 is deferred) | same as the step boxes | never | n/a |
| Player card | hue-150 card; the video keeps its width | n/a | n/a | n/a | n/a | the card appears only when the left column is shown; tasks without media show no card |

**Motion** (emil-design-eng)
- Nav links are used tens of times per session, so the only transition is a 120ms `ease` on `background-color` for hover. Press feedback is instant.
- The cue fill is a state change that is triggered often, so it has **no transition**: it appears at the moment of the click.
- No new keyframes.
- The reduced-motion fallback, `@media (prefers-reduced-motion: reduce)`, removes the 120ms hover transition and the press shift on `.epi-link`.

**Mobile (≤700px)**
- The nav is a normal block after the task, with practice tips and then the nav.
- The links get `min-height: 32px` and `padding: 6px 10px` to meet the DESIGN.md tap target. Today's targets are about 20px.
- No sticky bar.
- No player card: the mobile fixed player keeps its current look.
- The resizer does not apply on phones, as today.

**Night mode**
- The card is #111 with a #333 border, and the task area #000 as today.
- Links use the night `--a-color` (#565), and the playing cue uses `hsl(150, 50%, 28%)` with a #ddd glyph.
- Check that no light surface remains (TP-THEME-04).

**Accessibility**
- The nav is now `<a href>`, so it is reachable with Tab, opens with Enter, and supports middle-click and new tabs.
- Disabled controls have `aria-disabled` and no href.
- The nav containers get `<nav aria-label="Episodes">`.
- The playing state is not shown by colour alone: the glyph also changes ▷→‖.
- Text contrast on the new surfaces is ≥ today's.

**Alternatives rejected**
- A scrollable list of all episodes with titles: the user chose the compact bar.
- Tinting the whole playing line: lines are not elements, so it would need a parser change.
- A new accent colour: DESIGN.md allows only existing hues.
- Moving the nav under the fixed player on mobile: it would take scarce top space.
- A stronger, darker task background: it would compete with the text.

**What qa-tester checks visually**
- 1440×900 and 1280×800, day and night, on `_content/en/a2/eaw/eaw01.txt?video-size=50%`:
  - the video is about half the width;
  - the video height is ≤55% of the window;
  - the nav sits under the video and stays while scrolling;
  - the two areas are distinguishable;
  - no bar overlays the transcript.
- 1280×600: the height cap holds.
- 390×844: the nav is at the end of the task, no sticky strip, the tap targets are ≥32px, and the Settings tag is closed after a first close.
- A ▷ click shows the green fill; another ▷ moves it; Escape clears it.
- The "half" hover control works.
- `impeccable detect --changed` shows no new findings on changed lines.

## Risks / Trade-offs

- **[Every task's look changes slightly]** The task tint and border are on `.task-body`, which all tasks use, and the player card is on every media task. → Listed as expected differences for `compare-task-renders.py`. Any other difference is a regression.
- **[The card padding shifts the video by 6px and could break the fixed mobile player]** → The card styles go inside a `min-width: 701px` media query only.
- **[A `%` cap at very wide and short windows makes the video narrower than 50%]** → Intended. The text column then grows, up to its existing 900px max-width.
- **[The words page gets the new nav labels in its own bar]** → It is in scope. qa-tester opens a words-page episode, with a `dir.info` series on the words page, and checks the nav still works.
- **[Learners who closed Settings before this change see it once more on `show-settings` series]** → Acceptable one-time cost (D1).
- **[`getEpisodePosition` can misread file names with several numbers]** → It reuses `changeEpisodeUrl`'s matching rule; when the result is out of range, it shows no counter.

## Migration Plan

- No data migration.
- The owner updates `en/a2/eaw/dir.info` on drmedia (proposal, What Changes) after this change is deployed. Before that, the code changes already apply: settings are remembered, the nav is rebuilt, the areas are separated and the cue is marked. The video stays at 400px until `video-size=50%` is set.
- Rollback: revert the commit. The localStorage value `'0'` is harmless to old code, which removes the key on the next close and treats `'0'` as truthy, meaning it shows the panel.
