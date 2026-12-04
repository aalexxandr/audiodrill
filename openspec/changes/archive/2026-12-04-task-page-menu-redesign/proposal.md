# Proposal

## Why

The Task page got a teal card design, but the ⋮ button, the menu it opens and the settings sheet opened from that menu still look old: a large olive-green list, a bright button, and night labels that are hard to read (Q18).

## What Changes

- ⋮ button: new style that stays small and barely visible until hovered or focused.
- Menu: a card in the Task page theme, day and night, with smaller rows.
- Menu items in two groups: page actions first ("Play lines", "Settings", "Help"), then the site sections ("Home" to "Resources"), split by a divider. Same items, same targets.
- Settings sheet (menu → Settings, Ctrl+`,`, "More settings", vocabulary mode button): the same theme as the settings panel under the video, readable at night.
- Task page only (owner decision).

## Out of scope

- The menu on `words/`, info pages and the embed demo.
- The footer, the Help window, new menu items or new copy.
- Which settings the sheet contains and what they do.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `task-page-appearance`: look of the menu button, the menu and the settings sheet.
- `ui-settings`: the top menu is no longer green on the Task page, and its items are grouped there.

## Impact

- `task.html` only. `parts/bottom-bar.js` and `parts/shared.css` are not changed, so other pages are not affected.
- No new dependency or CDN.
- Catalog: TP-MENU-01 (item order) changes on purpose; `docs/DESIGN.md` and `docs/KNOWN_ISSUES.md` (Q18) are updated.
