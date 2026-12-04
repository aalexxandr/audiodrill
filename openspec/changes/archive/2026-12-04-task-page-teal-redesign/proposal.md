# Proposal

## Why

The owner asked for a new visual direction for the Task page, using `eaw01` as the reference. The page reads as a wall of text with small, mixed-style controls. Of three mock-ups the owner chose variant A (teal and amber).

## What Changes

- Teal and amber palette for the Task page, with a night-mode counterpart: tinted page, white cards, teal actions, teal gaps and dropdowns (amber until the sixth round).
- Numbered playable lines become rows: number column, play or speak button, hanging indent, and a highlight over the whole row while its fragment plays.
- Play and speak buttons become one tinted square style; the playing one is filled.
- Settings: a full-width card header when closed, and a card when open. It keeps the existing gear icon (the mock-up's sun-like icon was an error).
- Episode navigation becomes a card in the same style.
- Second round (owner feedback): centred play and pause glyphs with no shift between them; settings closed unless the learner opened them; episode navigation laid out as in the mock-up; teal overlay messages ("Playing 1 of 2"); card style for the "Practice tips" blocks under the text, including their "Explore new vocabulary" and "Settings" sections; an always visible video size row under the video.
- Third round: restyle the inside of the settings panel, including Advanced settings. Same controls, same order, same behavior.
- Fourth round: align the countdown with the overlay text, move the overlay close button off the edge, and make the titles of collapsible blocks open them, with a hover effect. The open settings header keeps the arrow at the right edge and has a hover effect; the separate × is removed.
- Fifth round: one hover surface for a collapsible title and its arrow; input fields and the "Start practicing" button in the theme; the same border and radius for the left and right cards.
- Sixth round: gaps and dropdowns change from amber to teal; correct and wrong answers show a colored border as well as colored text; focus gets a clear outline.
- No header bar. Nothing new takes space at the top; the existing top-right menu button stays.

## Out of scope

- `words/`, `embed.html`, info pages, the landing page.
- The shared top menu panel and footer.
- Task markup syntax and parser output strings; content on drmedia.
- New fonts, new features, a series breadcrumb.
- Rows for lines that are not numbered or have no play or speak button.

## Capabilities

### New Capabilities

- `task-page-appearance`: how the Task page presents colors, cards and numbered playable lines.

### Modified Capabilities

- `ui-settings`: a task's `show-settings` no longer opens the settings panel.

## Impact

- `task.html` only (style block, one DOM post-processing step after a task renders, the playing-cue marker).
- No `parts/*.js` file and no `parts/shared.css` change is planned, so other pages are not affected.
- Applies to every task opened in `task.html`, not only EAW. This counts as a task rendering change.
- Docs: `docs/DESIGN.md`, `docs/TASK_PAGE_TESTS.md`.
- No new dependency or CDN.
- Builds on the uncommitted `episode-page-layout` change; commit that one first so the two diffs stay separate.
