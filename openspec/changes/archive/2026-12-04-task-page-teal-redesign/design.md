# Design

## Context

See proposal.md. A rendered line is not an element: it is a text node such as `4. `, a button (cue, or TTS button inside `div.inline`), a sibling `div.inline` with the sentence, then `<br>`.

Code that depends on this shape:
- `speakLangText` (`parts/tts.js`) reads the button parent's `nextSibling` for the text.
- `getClickedTextFragment` (`task.html`) walks siblings and up to two parents, stopping at `BR`.
- `tstore.sentences.init` numbers sentences; translation tips use those numbers.
- `markCuePlaying` marks the playing cue.

The existing gear is `gstore.settingsIcon`.

## Goals / Non-Goals

**Goals:** variant A on the Task page; rows without changing what the parser produces.

**Non-Goals:** a theme system; restyling other pages; new markup syntax.

## Decisions

### D1. Rows are made after rendering, not in the parser
A new function in `task.html`, called at the end of `afterTaskLoaded` (after `sentences.init` and cloze preparation), wraps each matching run of nodes in `div.task-line` and puts the number in `span.line-num`. Nodes are moved, not recreated, so handlers and values survive. It looks at the transcript and inside collapsible blocks.

Alternative: emit rows from `highlightText` / `parseTextFile`. Rejected: regex order is fragile and the change would reach `words/` and external tasks.

### D2. Sibling structure is preserved
Inside the row, the button wrapper and the sentence wrapper stay siblings. The `<br>` stays after the row, hidden by `.task-line + br`. This keeps `speakLangText` working and keeps the text walker from crossing into the next line.

### D3. Hanging indent, not grid
The row has left padding and a negative `text-indent`; the number and the first button are inline-blocks inside that indent. A grid would split a line with several sentences or loose text nodes into cells.

### D4. Number stays real text
`4.` stays in the DOM as text, so copying and `innerText` (translation) are unchanged. CSS only aligns it.

### D5. Colors are scoped to `task.html`
New variables in the `task.html` style block, defined for `:root` and `:root.night-mode`, named as in the other color pairs. Shared variables are not redefined, so `words/` and info pages keep their look. Starting values, to be tuned on screenshots:

| Use | Day | Night |
|---|---|---|
| page | `#F0FDFA` | `#0D1117` |
| card / border | `#FFFFFF` / `#CFE8E4` | `#161B22` / `#2A323C` |
| text / heading | `#134E4A` / `#115E59` | `#C9D1D9` / `#E6EDF3` |
| action | `#0F766E` | `#2DD4BF` |
| button / playing row tint | `#E3F4F1` | `#12332F` |
| gap fill / border / text | `#F0FDFA` / `#5AAEA4` / `#134E4A` | `#0F2624` / `#2F7D73` / `#C9D1D9` |

Colors that a task sets itself in its markup are left alone.

### D6. Supersedes parts of `episode-page-layout`
The card, tint and green cue fill added there take the new values. The green playing fill is replaced by the teal one.

### D7. Second round
- Glyphs: play is a font character and pause is a bordered inner `span` of another height, which causes the shift. Draw both with CSS in one fixed-size box.
- Overlay: restyle `.overlay` in `task.html` only, so `words/` is unchanged.
- Video size: the three controls move from a hover overlay to a labelled row (Small, Half, Large) in the player card, above the episode navigation.
- Settings: the `show-settings` x-var stops opening the panel.

### D8. Inside the settings panel
Styles live in `task.html`, scoped to `#playerManualControls`. Markup changes only where a row cannot be aligned without a wrapper; ids and handlers stay. Shared switches from `parts/shared.css` are recoloured only inside this panel.

### D9. Collapsible titles
Changes live in `task.html`, so `words/` is unchanged. After a task renders, a title and its arrow are joined into one clickable row; nodes are moved, not recreated, as for numbered rows. Keyboard focus stays on the arrow button.

### D10. Settings header
The × is hidden only in the panel under the video. The settings sheet opened from the top menu keeps its ×, the only visible close button there.

### D11. Hover, fields, cards
`task.html` only. Title and arrow are wrapped in one row; because `X-P` finds the block by sibling order, the arrow of a wrapped row calls a `task.html` function that looks from the row instead.

### D12. Teal gaps and dropdowns
Replaces the amber of variant A (owner, sixth round). `task.html` only; shape stays (6px radius, 2px bottom border), as do widths and "view gaps".
- Unanswered: D5 gap colors. The text is the normal text color, not teal, so it is not read as a correct answer.
- Correct (`.green`): same fill; border and text `#047857` (night `#34d399`). The shared `#095` was below 4.5:1 on the fill (owner decision).
- Wrong (`.red`): same fill; border and text `#b91c1c` (night `#f87171`), for the same reason.
- Focus: outline in the action color.
- Hints such as `r__` are field values, so they use the normal text color; real placeholders (text-to-cloze mode) are muted.

Rejected: white fields with an underline only (gaps are easy to miss); softer amber.

## UI/UX

During apply: `shape` added no new direction. Rows use a hanging indent with inline-blocks instead of D3's absolute positioning, because absolute and flex boxes add line breaks to `innerText` (translation). Night links in the task text use the teal action color.

Direction chosen by the owner from mock-ups built on `ui-ux-pro-max` palettes (variant A). Mode: Operate. impeccable `shape` has not been run; run it and `emil-design-eng` at the start of apply.

- **Reuse:** `gstore.settingsIcon`, `#player-with-settings`, `.epi-link`, `.cue-playing`, existing cloze classes.
- **Icons:** existing play-triangle classes and TTS speaker SVG, restyled as a 28px tinted square. No icon library.
- **Header:** none. Rejected: the mock-up's brand and breadcrumb bar (takes vertical space).
- **States:** default tinted button; hover (pointer devices only) slightly darker; focus visible outline; active 1px press; playing filled; disabled dimmed. Loading, error and empty states of the page are unchanged.
- **Motion:** cue and speak buttons have no transition, so the playing fill switches at once; collapsible titles fade their hover background in 120ms; hover styles apply only with `(hover: hover) and (pointer: fine)`; none under `prefers-reduced-motion`.
- **Mobile (700px and below):** narrower number column; buttons keep at least a 32px target; the player stays fixed on top; episode nav stays after the text.
- **Accessibility:** 4.5:1 text contrast in both modes; the playing state differs by fill, not by hue alone.
- **Rejected:** variant B (indigo, circled numbers compete with the play button), variant C (dark by default).
- **QA visually:** rows and wrapping on `eaw01`, teal gaps and dropdowns before and after answering and on focus, closed and open settings, night mode, 375px.

## Risks / Trade-offs

- [Rows change task rendering for all content] → match only number + button; compare renders across the content snapshot (needs the owner's go-ahead, see tasks).
- [A text feature relies on the old shape] → D2, plus targeted checks of speak buttons, word click, translation tip, line reader, gap maker, vocab.
- [Numbering inside paired lines, tables or RTL text] → skip matches that are not direct children of the transcript or a collapsible block; mirror the padding for `rtl`.
- [Task-defined colors on a new background] → check tasks with color markup in night mode.
