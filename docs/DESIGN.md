# Design system (as built)

This file records the visual and interaction language **already in production**. It is the brief for every UI/UX decision, including those made with the `impeccable` skill, which loads this file automatically. New UI should look like it was always part of the site. Extend the system only when no existing pattern fits, and update this file when you do.

## Principles

1. **Quiet and utilitarian.** Light surfaces, gray text, few borders and almost no imagery. The content and the media player are the focus.
2. **Content first, controls on demand.** Controls are small and often hidden behind menus, tooltips or hover. Settings live in a panel, not on the page.
3. **Instant and lightweight.** Use no web fonts, icon fonts, frameworks or images where a Unicode glyph or inline SVG will do.
4. **Every screen works in day and night mode, and on a 375px phone.**
5. **Language-learning ergonomics.** Text is large enough to read comfortably, words can be clicked, and hotkeys exist for power users.

## Color

Shared tokens live in `parts/shared.css:1-51`. Variable names encode the day/night pair, so `--color-777-eee` is `#777` by day and `#eee` at night.

| Role | Day | Night | Token / where |
|---|---|---|---|
| Body text | `DarkSlateGray`, `#777`, `#666` | `#776633` (olive-brown) | `--color-text`, `--dark-gray`, `--dark-gray2` |
| Muted text and borders | `#999`, `#ccc`, `#ddd`, `#eee` | `#555`, `#444` | `--dark-gray3`, `--color-ccc-444`, `--color-ddd-555` |
| Link / accent | `#2069a0`, hover `#206090` | `#565`, hover `#676` | `--a-color`, `--ah-color` |
| Surfaces | white | `#282828`, `#111`, black | `--color-white-darkgray`, `--color-white-darkergray` |
| Hover / press overlay | `#0001` / `#0002` | `#fff2` / `#fff3` | `--color-overlay-s`, `--color-overlay-m` |
| Brand green tint (hue 150) | bar `hsl(150,40%,98%)` with borders `hsl(150,30%,95%)`; task background `hsl(150,40%,99%)`; top menu panel `hsl(150,22%,40%)`; strong buttons `hsl(150,70%,37%)` | — | `parts/bottom-bar.js:13,246-248`, `task.html:235,818` |
| Correct / success | `#095`, light `#efe` | | cloze checks, `gstore.goodJob` |
| Wrong / alarm | `#e11a`; alarm background `#fdc` | | `displayAlarmMessage` |
| Highlight | flash `#ffdf66`; marked text `hsla(265,85%,94%,.6)` (lavender) | | `.bg-highlight2`, selection marks |
| Recording | mic `lightcoral`, `red` on hover | | `parts/stt.js` |
| Toggle on | `#17e` | | `.switch` |
| Player card (Tasks page, desktop) | `hsl(150,35%,96%)`, border `hsl(150,25%,88%)` | `#111`, border `#333` | `--color-g96-111`, `--color-g88-333`; `#player-with-settings` in `task.html` |
| Playing cue fill | `hsl(150,70%,37%)` with a white glyph | `hsl(150,50%,28%)` | `--color-g37-g28`; `.cue-playing` in `task.html` |
| Task page theme (teal by day, warm olive at night) | page `#f0fdfa`, card `#fff` / `#cfe8e4`, text `#134e4a`, action `#0f766e`, tint `#e3f4f1`, gap and dropdown `#f0fdfa` / `#5aaea4` / `#134e4a` | page and card `#000`, border `#2e2a1b`, text `#aa9458`, headings, links and action `#8ea886`, muted `#8b8160`, tint `#12170e`, gap and dropdown `#0e110a` / `#62765a` / `#aa9458` | `--color-f0fdfa-000` and the other variables in the `task.html` style block, which also sets `--color-text`, `--a-color` and `--ah-color` (`#a9bfa0`) at night for this page. Task page only; it replaces the player card and playing cue colors above. A correct or wrong gap or dropdown colors its border and text: `#047857` / `#b91c1c`, night `#34d399` / `#f87171` (`.green`, `.red`); keyboard focus has a 2px outline in the action color |

**Rules:** colors that must change at night go through a CSS variable. To add one, define it in both `:root` and `:root.night-mode`, and name it after its value pair. Keep the established misspelled token `--btn-lighgray`.

## Typography

- Text uses `Arial, Helvetica, sans-serif` with no web fonts. Dictionary and reference panels use `"Times New Roman", Times, serif` (`.font-times`). Gaps (`x-gap`) use `Consolas`, and `kbd` uses monospace.
- Sizes are percentages through utilities (`.font-75pc`, `.font-80pc`, `.font-90pc`, `.font-130pc`, `150%`) or fluid values (`calc(16px + 0.5vmin)` for task text). Line-height is usually `1.5`.
- Headings use `font-weight: normal`. Emphasis uses `600` (`.semibold`).
- Small labels use `font-variant: all-small-caps` with slight letter-spacing.

## Shape, depth, surfaces

- **Radius:** 6px is the default (`.rounded`). Small controls use 3-5px, circles (icons, mic, close) use `50%` (`.rnd`), and toasts and pills use 50px.
- **Shadows:** floating panels use `.box-shadow` (`0 6px 12px rgba(0,0,0,.2), 0 8px 20px rgba(0,0,0,.19)`), which becomes `#222` at night. Light cards use `0 1px 5px rgb(0 0 0 / 16%)`. Tooltip menus use `0 2px 6px rgba(0,0,0,.2)`.
- **Frosted glass** for floating panels and menu buttons: `backdrop-filter: blur(10px); background: rgba(255,255,255,.82)`.
- Borders are rare. When used, they are `1px solid` light gray (`.border-lgray`, `.border-solid-1px`).

## Components (reuse these)

| Need | Use | Where |
|---|---|---|
| Neutral button | `.plain-button`: transparent, inherits color; hover `--color-overlay-s`, press `--color-overlay-m` plus a 0.7px shift | `shared.css:979` |
| Icon button | `.action-icon`: 6px radius, background on hover | `shared.css:942` |
| Slightly darker button | `.btn-darker` (`backdrop-filter: brightness`) | `shared.css:~595` |
| Light gray button | `.btn-lighgray` | `shared.css` |
| Close | `&times;` with `.close-x` / `.close-x0` / `.close-x01` (plus `.rnd .gray2 .gray-onhover .gray-bg-onhover`) | `shared.css:174` |
| Yes / No | `.yesno-button`: dotted-border pill | `shared.css:628` |
| On/off setting | `class ToggleSwitch` (`.switch`, `.slider.round`); persists to localStorage | `task.html:2890` |
| Numeric setting | `<input type=range>` with a `<datalist>` for ticks | settings panel |
| Toast | `displayMessage(txt, msec)`: bottom-center `.overlay`. On the Tasks page it is a card with a teal border (alarm messages keep their own style) and fits the width at 700px and below | `audiodrill-task.js:93`, `task.html` |
| Column divider | 16px gutter between the player and text columns with an 8×44px outlined pill handle (no fill, muted border, three dots) that stays in the middle of the window; drag, arrow keys or Home/End to resize, double-click or Enter to reset. On hover, focus and drag the pill turns to the action color and a 1px line fades in along the gutter, behind the pill (the pill is filled with the page color). The handle nudges sideways twice the first time a learner sees it (once per browser, not with reduced motion). Player at least 240px, text at least 360px; dragging 40px or more past that limit (or Right at the widest width) moves the text below a full-width video, and dragging back restores two columns (not for audio). The full-width ("cinema") layout, also used by `?m=` and `video-size=max`, shows the video alone, fully inside the window, on a black band as wide as the window and as tall as the video, in day and night mode (no band for audio); the settings bar and the text keep the normal page colors; the divider is a 16×72px grab area with the same pill at the video's right edge (faint while the pointer is over the video, full on hover and focus, always faint on touch); the ⋮ button uses `mix-blend-mode: difference`, so it is white over the video and dark over the text. Above 700px only | `task.html` (`#col-splitter`, `tstore.colSplit`) |
| Settings panel | Header row (it closes the panel; no ×), then rows with the label left and the control right; teal switches and sliders, teal focus on fields; "Looping" and "Pause" are cards (the "Pause" card also holds Misc., font size and the media loader) | `task.html` (`#playerManualControls`) |
| Collapsible titles | The title and arrow form one clickable row with one hover surface; words inside a title are not spoken on click | `task.html` (`decorateFoldTitles`, `.fold-row`) |
| Task page cards and fields | All cards: 1px border, 12px radius, no outer second border. Text entry fields: card background, thin teal border, 8px radius, teal focus. "Start practicing" is the filled teal button | `task.html` |
| Practice tips | Tinted cards inside the card under the text; the colors override the inline ones from `tstore.howToPractice` | `task.html` (`#practiceTips`) |
| Error toast | `displayAlarmMessage(txt)` (`.alarm-bgr`) | `audiodrill-task.js:97` |
| Loading | `.screen-shade` with "Loading" and a CSS `.spinner` | `shared.css:681` |
| Tooltip | `tip="…"` attribute: HTML allowed, `|_Ctrl_|` keycap syntax; rendered by `gstore.tips` (`.tooltip-text`, slategray background, white text) | `shared.css:240` |
| Info panel | `displayInfopage(html)` | `audiodrill-task.js` |
| Collapsible | `Heading {{{ … }}}` in task markup | `docs/CONTENT_FORMATS.md` |
| Attention flash | `.bg-highlight2` (`bg-hi` animation) | `shared.css` |
| Episode navigation | `getEpisodeNavigation()`: `<nav class="epi-nav-bar">` with `a.epi-link` ("‹ Previous", "Next ›", "All episodes"), `.epi-counter` ("Episode N of M") and disabled `span.epi-link.discolor`. On the Tasks page it sits under the video on desktop (`#episode-nav-side`) and after the task otherwise (`#episode-nav`) | `audiodrill-task.js`, `shared.css` (`.epi-link`), `task.html` (on the Tasks page: Previous at the left, Next at the right, counter over "All episodes") |
| Numbered playable line | `.task-line`: number, 28px tinted play or speak button (32px at 700px and below), hanging indent; `.task-line-playing` tints the row. Built after rendering from lines that start with `N.` and a button | `task.html` (`decorateTaskLines`) |
| Playing cue | `.cue-playing`: teal fill on the cue button while its fragment plays, with a play-to-pause swap; both glyphs are drawn with CSS in the centre of the button, so nothing shifts; no transition | `task.html` (`markCuePlaying`) |

## Icons

- Most icons are **inline SVG strings in JS** with `stroke="currentColor"`, so they follow text color and night mode: `gstore.chevronIcon`, `speakerIcon`, `printIcon`, `settingsIcon` (`audiodrill-task.js:~439-622`), `uiblox.shareIcon` (`bottom-bar.js`). Add new icons the same way.
- **Unicode glyphs** are also used as icons. Add `&#xFE0E;` so they render as text, not emoji: ▶ ▷ ▸ × ✓ ✕ ✔ ✖ 🔎 📖 ✦ (Ask AI) ⚙ 🗣 ☼ ☾ ↓ ℹ.
- Only two icons are SVG files, `copy.svg` and `folder.svg`. Don't add icon libraries or icon fonts.

## Layout

- **Tasks page:** two columns. The left column is sticky and holds the player, the episode navigation and settings, on a card (desktop). The right column holds the transcript and task. Beside a player it fills the rest of the page; without one it has a max width of about 900px. Series pages can set `video-size=50%` for a half-and-half split; percentages are capped at 55% of the window height. A width the learner set with the divider wins over the task's `video-size`, but not over `?video-size=`.
- **Words page:** a text area on the left and a reference panel on the right.
- **Landing page:** sticky top menu, centered content up to 1200px, and image cards that go from 3 columns to 2 to 1.
- **Menus:** a `&vellip;` button fixed at the top right opens a green slide-in top menu (`uiblox.topMenuHtml`). The Task page overrides it in `task.html`: a faint button, a themed card menu with the page actions first (`groupTopMenu`), and a settings sheet styled like the settings panel. A change to the shared menu markup has to be checked against these overrides.
- **Footer:** the shared `#bottomMenu`, with columns Activities / Info / About plus the Google Translate widget.

## Responsive

- Layouts are desktop-first, built with `max-width` media queries. The **main breakpoint is 700px** (`shared.css:1097`, `task.html:687`, `words/index.html:493`). The landing page uses 768px and 480px. `task.html` also has queries at 530px and 400px.
- **Mobile (≤700px):** columns stack, the player is fixed at the top, `#top-mobile-box` becomes a 40px top bar of 32px icon buttons, and scrollbars are narrower. Use `.hide-on-mobile` and `.show-on-mobile`.
- Touch devices are detected with `tstore.canHover = matchMedia('(hover: hover)')`. **Hover-only affordances need a tap alternative.**

## Night mode

- Toggle it with the `☼ Day mode / ☾ Night mode` switch or Shift+F11. It is stored in `localStorage.nightMode` and can be forced with `?nightmode=1`.
- An inline script applies it before first paint (`task.html:17-31`) by setting `:root.night-mode`.
- Elements with `data-themeable` get the `.night-mode` class from `setNightMode()`.
- The night palette is black and dark-gray surfaces, olive-brown text and muted green links. **Night mode does not follow `prefers-color-scheme`.**
- Every new component must be checked in both modes.

## Motion

Motion is minimal: hover and press feedback, the highlight flash, the spinner and slide-in menus. Keep transitions short (≤200ms) and decorative only.

- Use CSS transitions and keyframes, or the Web Animations API. Never add an animation library.
- Respond immediately on press. Use `ease-out` for things entering and a short `ease-in` for things leaving. Animate only `transform` and `opacity` where possible.
- Every new animation needs a `@media (prefers-reduced-motion: reduce)` fallback that removes it or turns it into a simple fade.

## Accessibility: baseline and minimum for new UI

The existing UI relies on `title=` tooltips and clickable `<div>`s, and has only a few ARIA attributes. **New UI should do better without changing how the site looks:**
- Use `<button>` for actions and give icon-only controls a `title` or `aria-label`.
- Keep the visible focus outline (`* {outline-color: var(--a-color)}`, `.show-focus`).
- Keep text contrast at least as strong as the existing grays. Don't go lighter than `#777` on white for body text.
- Don't rely on color alone for correct/wrong feedback. Also show a ✓/✕ glyph or text.
- Make tap targets at least 32px on mobile, matching the existing mobile bar.

## Don't

- Introduce web fonts, CSS frameworks, icon libraries, UI libraries or CDN scripts.
- Add a new color without a night-mode counterpart.
- Restyle existing components as a side effect of a feature.
- Use heavy shadows, gradients or decorative imagery inside the app pages.
