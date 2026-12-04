# Design

## Context

The button, the menu and their `<style>` come from `uiblox.topMenuHtml` (`parts/bottom-bar.js`), injected into `#top-menu` by `setTopMenu` on every page. The injected style comes after the `task.html` style block. The settings sheet is `#top-controls` in `task.html`, with inline background styles; controls are moved into `#top-settings`. `setVideoSize` sets an inline black background on `#topMenuBtn` for full-width video.

## Goals / Non-Goals

**Goals:** the menu, its button and the sheet match the current Task page theme.

**Non-Goals:** changing shared menu markup or other pages.

## Decisions

### D1. Override from `task.html`
Selectors start with `body` and an id so they beat the injected style. Alternative: restyle `bottom-bar.js` for all pages. Rejected by the owner.

### D2. Regroup by moving nodes
After the menu is injected, a small `task.html` function moves the existing links and adds one divider. Handlers stay on the nodes. Alternative: CSS `order`, rejected because Tab order would not match what is seen.

### D3. Reuse the theme and panel styles
Colors are the existing `task.html` variables. The sheet reuses the switch, slider and select styles of the settings panel by widening those selectors.

## UI/UX

Starting values, to be refined with impeccable `shape` and `emil-design-eng` at the start of apply.

- **Button:** same place and about the same size; no solid white disc; muted color at reduced opacity; full opacity on hover and focus (the open menu covers the button). A 32px tap area on phones without a bigger mark.
- **Menu:** card, 1px theme border, 12px radius, soft shadow, in the corner, covering the button; rows of about 16px text with the tint on hover and focus; × stays.
- **Sheet:** same card; place and × unchanged; it reuses the settings panel selectors. It scrolls only in windows 600px high or less, so info tips are not clipped elsewhere.
- **Motion:** the menu and sheet open instantly, as today; only a 120ms opacity fade on the button, off with reduced motion.
- **States:** default, hover, focus-visible, active. No loading, error or empty states.
- **Accessibility:** keyboard order follows the visual order; the button keeps its `title`.
- **Rejected:** hiding the button until the pointer moves (no equivalent on touch); icons for every item (new artwork).
- **QA visually:** day, night, 375px, a short screen, full-width video, the button over video on a phone.

## Risks / Trade-offs

- [A faint button is below the 3:1 icon contrast when idle] → owner's request; full contrast on hover and focus.
- [Over the video on a phone a faint mark may vanish] → keep a light translucent backing there.
- [A shared menu change later may not match these overrides] → note it in `docs/DESIGN.md`.
