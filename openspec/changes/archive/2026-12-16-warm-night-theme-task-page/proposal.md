# Proposal

## Why

The client dislikes the Task page night theme (teal and cool gray on blue-black) and prefers the original warm look: `#776633` text and `#565` headings on black. Those exact values are hard to read (about 3.7:1 and 3.4:1 on black), so the look comes back with brighter shades.

## What Changes

- The Task page night theme becomes pure black with olive-gold text and sage-green headings, links and actions. Body text is about 7:1.
- Cards, gaps, dropdowns, buttons, the playing row, overlays, the settings panel and the menu follow the same palette.
- Controls that today fall back to the dim shared night colors on the Task page (`#776633`, `#565`, `#444`) get the readable values too.
- Green and red answer colors stay. Day mode does not change.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `task-page-appearance`: night mode has its own warm palette on a black background instead of the teal one.

## Impact

- `task.html` only: the style block.
- No `parts/*.js` file and no `parts/shared.css` change, so `words/`, `embed.html`, info pages and the landing page look as before.
- Task content uses the page's styles, so this counts as a task rendering change (colors only, night mode only).
- `docs/DESIGN.md` (Task page theme row) and `docs/TASK_PAGE_TESTS.md`: TP-MEDIA-01, TP-SET-18, TP-CLOZE-10, TP-THEME-04 change their expected night colors.
- No new dependency or CDN.

## Out of scope

- The night theme of other pages and of the shared menu and styles.
- Day mode, layout, sizes, fonts, motion, markup and parser.
- Colors that a task sets itself in its markup.
- A theme picker.
