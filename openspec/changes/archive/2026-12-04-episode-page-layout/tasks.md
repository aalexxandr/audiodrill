# Tasks

## 1. Settings panel respects the learner (D1)

- [x] 1.1 In `task.html`, make `hideSettings()` store `showSettings` = `'0'`, make the startup check (`task.html:2984`) open the panel only for `'1'`, and make the `show-settings` x-var (`task.html:3717`) open it only when the stored value is not `'0'`. Verify in the browser: on a fresh profile, `/task.html?t=/__fx__/ep/ep02.txt`-style `show-settings` tasks open the panel; after × the next episode keeps it closed; reopening and reloading keeps it open.
- [x] 1.2 Update the catalog and script: TP-SET-01 (closing stores `showSettings` = `0`, not removed) in `docs/TASK_PAGE_TESTS.md` and `tp_set_01` in `.claude/scripts/task-page-regression.py`; add a case TP-SET-15 "show-settings respects a close" (P1 · agent) plus its Inventory row. Verify the script's TP-SET-01 passes on the working tree.
- [x] 1.3 Update `docs/ARCHITECTURE.md` (localStorage: `showSettings` is `1`, `0` or absent) and `docs/CONTENT_FORMATS.md` (`show-settings` opens the panel unless the learner closed it). Verify both lines read correctly.

## 2. Video size: height cap and "half" control (D2, D3)

- [x] 2.1 In `setVideoSize` (`task.html:3305`), cap widths that come from a `%` value or the new `'half'` command so that height ≤ 55% of `innerHeight`; leave pixel, legacy, `min`, `max`, `smaller`, `bigger` unchanged. Verify at 1440×900 that `video-size=50%` gives about 720px, and at 1280×600 that the video height is ≤ 330px; TP-URL-09 (`video-size=300`) still passes.
- [x] 2.2 In `initVideoResizer` and the `.video-size` CSS (`task.html:410-459`), add the middle "half" box (order smaller, half, bigger; `width: 32%; height: 57%`; tooltip `'Half\00A0the\00A0page'`) and keep `vctrl` disabling only the step boxes. Verify by hovering the video: three boxes, tooltip shown, a click on "half" sets 50% under the cap.
- [x] 2.3 Update TP-SET-13 in the catalog and `tp_set_13` in the script (three controls; "half" sets about 50% of the max width) and the Inventory row. Verify the script case passes on the working tree.

## 3. Episode navigation (D4, D5, D6)

- [x] 3.1 In `parts/audiodrill-task.js`, add `getEpisodePosition(url)` (episode-list index or file-number minus `first-episode:`; nothing when out of range) and `episodeLinkClick(event, key, href)` (modifier or non-primary button → default; else `changeEpisode` and `return false`). Verify in the console on `/__fx__/ep/ep02.txt`: position is `{n: 2, total: 3}`.
- [x] 3.2 Rewrite `getEpisodeNavigation` to return `<nav aria-label="Episodes" class="epi-nav-bar">` with `‹ Previous`, `Episode N of M` (when known), `Next ›`, `All episodes` (only with `index-file:`), enabled items as `<a class="epi-link" href=… onclick="return episodeLinkClick(…)" title=…>`, disabled as `<span class="epi-link discolor" aria-disabled="true">`, and no `id`. Verify on ep01/ep02/ep03 the labels and disabled states, and that Ctrl/⌘-click opens a new tab while a plain click loads in place with Back working.
- [x] 3.3 In `task.html`, add `<div id="episode-nav-side">` inside `#player-with-settings` after the player box; make `episodeBar` fill and hide both containers; drop `.bottom-control` from `#episode-nav`; add CSS: `.epi-link` states per design.md UI/UX table (hover 120ms `ease` background gated by `(hover: hover)`, instant press shift, reduced-motion fallback), side copy hidden at ≤700px, `#episode-nav` hidden at >700px when the left column is visible, 32px tap targets at ≤700px. Verify at 1440 (nav under the video, sticky with it, nothing over the transcript), at 390 (nav after the task), and on a no-media episode (nav after the task).
- [x] 3.4 Check `words/index.html` with an episode series (open a words-page game from a folder with `dir.info`): the new labels render in its bar, links work, and its `changeEpisode` is called. Fix only what the shared change breaks there.
- [x] 3.5 Update the catalog: TP-EPI-01..04 (new labels, counter, links, placement, disabled `span`), TP-LOAD-12 wording, TP-RESP-02/03 (nav placement), the Inventory row for Episodes (`#episode-nav`, `#episode-nav-side`), and `SEL['episodeNav']` in the script if needed. Verify the script runs without selector errors.

## 4. Two work areas and the playing cue (D7, D8)

- [x] 4.1 In `parts/shared.css`, add `--color-g96-111`, `--color-g88-333` and `--color-g37-g28` to `:root` and `:root.night-mode`. Verify in DevTools that each variable has a day and a night value.
- [x] 4.2 In `task.html`, under `@media (min-width: 701px)`, give `#player-with-settings` the card (background, 1px border, 6px radius, 6px padding, `box-sizing: content-box`); change `.task-body` to `hsl(150, 40%, 98.5%)` and give `#transcriptText` the `1px solid hsl(150, 30%, 94%)` border. Verify at 1440 day and night: two distinct areas, the video still exactly its set width, no light panel at night (TP-THEME-04).
- [x] 4.3 In `markCuePlaying` (`task.html:2109`), toggle `cue-playing` on cue buttons; add `.cue-playing` CSS (green fill, white glyph, 4px radius; night colour via variable; no transition). Verify: ▷ click shows the fill, a second ▷ moves it, Escape clears it; TP-MEDIA-01, -06, -07, -08 still pass.
- [x] 4.4 Add the new variables, the episode nav component and `.cue-playing` to `docs/DESIGN.md` (Color table and Components table). Verify the rows name the file and selector.

## 5. Polish and integration

- [x] 5.1 (Done except `review-animations`, which only the user can start with `/review-animations`; the only motion is a 120ms background-color hover on `.epi-link`.) Run impeccable `polish` and `review-animations` on the changed UI and tune the surface lightness from screenshots at 1440×900, 1280×800 and 390×844 in both modes; then run `.claude/skills/impeccable/scripts/impeccable detect --json --changed` and fix new findings on changed lines. Record the final values in design.md D7.
- [x] 5.2 Run the `style-reviewer` agent on the diff and fix its blocking findings (CRLF, style, implicit globals, both pages that use `getEpisodeNavigation`).
- [x] 5.3 (Scope narrowed by the user on 2026-12-04: qa-tester tests only the specific changes; no all-snapshot comparison, full pre-check or area walks unless asked. Targeted run: PASS.) Make sure `_content/` exists (`python3 -I .claude/scripts/fetch-content.py`), then run the QA loop: `qa-tester` with "task rendering change" and "Task page change" — expected render differences: task box tint and border, the player card on media tasks, the new episode nav (labels, placement, links), the green fill on a playing cue; affected catalog areas LOAD, MEDIA, SET, PERSIST, EPI, RESP, THEME, VISUAL; intentionally changed cases TP-SET-01, TP-SET-13, TP-EPI-01..04, TP-LOAD-12, TP-RESP-02, TP-RESP-03, TP-VISUAL-01; new case TP-SET-15; also the words-page episode bar, and the design.md "What qa-tester checks visually" list on `eaw01.txt` with `&video-size=50%`. Fix every blocking bug and re-run until PASS. Add pre-existing bugs it reports to `docs/KNOWN_ISSUES.md`.

## Workflow follow-up

- After PASS, tell the owner to update `en/a2/eaw/dir.info` on drmedia: remove `show-settings`, set `video-size=50%` (optionally the same for `flatmates`, `peppa`, `pronun`).
- Commit with the `git-commit` skill (`feat(task): …`, footer `Refs: openspec/changes/episode-page-layout`); never push.
- Re-run `/impeccable critique` on the EAW page to compare with 21/36.
- Archive with `/opsx:archive` after review.
