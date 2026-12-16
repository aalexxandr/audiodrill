# Design

## Context

The `task.html` style block defines the theme as variables in `:root` and `:root.night-mode`. Some rules on the page still take shared night variables from `parts/shared.css` (`--color-text`, `--a-color`, and `body` color `--dark-gray`, which is `#444` at night). `.night-mode` there paints `#000` with `!important`.

## Goals / Non-Goals

**Goals:** the warm black look of the original, readable; one night palette across the whole Task page.

**Non-Goals:** changing day values or other pages.

## Decisions

### D1. Palette

| Use | Night now | Night new | Contrast on `#000` |
|---|---|---|---|
| page and card | `#0D1117` / `#161B22` | `#000000` | |
| card border | `#2A323C` | `#2E2A1B` | decorative |
| text | `#C9D1D9` | `#AA9458` | 7.1 |
| heading | `#E6EDF3` | `#8EA886` | 8.1 |
| muted text | `#9AA7B4` | `#8B8160` | 5.4 |
| action and links | `#2DD4BF` | `#8EA886` | 8.1 |
| on action | `#06231F` | `#000000` | 8.1 on the action |
| button and playing row tint | `#12332F` | `#12170E` | |
| gap fill / border | `#0F2624` / `#2F7D73` | `#0E110A` / `#62765A` | border 3.9 on the fill |
| right / wrong | `#34D399` / `#F87171` | unchanged | 10.9 / 7.6 |

Text keeps the olive hue of `#776633` and headings the gray-green of `#565`, each lifted in lightness. Black cards are separated by a warm border, not by a lighter surface.

Alternatives: the exact original values (fails 4.5:1); text at 5:1 or 9:1 (the owner chose 7:1); lifted dark cards (the client asked for a black background).

### D2. Rename the variables
Theme variables are named after their value pair, so the ones whose night value changes are renamed (for example `--color-134e4a-c9d1d9` to `--color-134e4a-aa9458`), with their uses. Keeping the old names would be a smaller diff but the names would state wrong colors.

### D3. Shared variables, on the Task page only
In the `task.html` `:root.night-mode` block, set `--color-text`, `--a-color` and `--ah-color` (hover `#A9BFA0`) to the new text and sage values, and give the night `body` the text color. The rule is `html:root.night-mode`, because `shared.css` is linked later and would win at equal specificity. `--dark-gray*` stay as they are because borders use them; the shared `.gray` and `.gray2` text classes get the muted color on this page, as does the footer text. `parts/shared.css` is not edited.

### D4. Literal colors
The night backing of the menu button on phones (`rgba(22, 27, 34, 0.7)`) becomes `rgba(0, 0, 0, 0.7)`.

## UI/UX

impeccable `shape` (Operate mode, refinement) and `ui-ux-pro-max` contrast and dark-reading lookups. The lookups offered no palette better than the client's own hues, so the hues come from the original and only lightness was tuned. Recorded owner answers: Task page only; text at 7:1.

- **Where:** `task.html` style block, the theme variables (about line 950) and the night overrides after them.
- **Reuse:** the existing variable system and selectors; no new classes.
- **States:** default sage; hover lighter sage `#A9BFA0` or the tint; focus 2px sage outline; active unchanged; playing filled sage with black glyph; disabled keeps its dimming; loading, error (alarm style unchanged) and empty as before.
- **Mobile and night:** same palette at all widths; day mode unchanged.
- **Motion:** none added or changed, so `emil-design-eng` and reduced motion do not apply. No UI copy, so `humanizer` does not apply.
- **Accessibility:** ratios in D1; links differ from body text by hue with little lightness difference, as in the original; correct and wrong still change the border as well as the text.
- **QA visually:** night `eaw01` and `default.txt`: headings against text, gaps before and after answering and on focus, playing row, open settings and Advanced, top menu, settings sheet, tooltips, overlay, practice tips, footer, divider, 375px; day mode identical to before.

## Risks / Trade-offs

- [A sage unanswered gap could look like a correct one] → correct is a much brighter emerald on both border and text; check side by side on screenshots.
- [Shared night rules with `!important` still win somewhere] → QA walks every night surface (TP-THEME-04).
- [Values look different on the client's screen] → each color is one variable, so a tune is a one-line edit.
