# Design

## Context

In the full-width layout (`#page-row.video-full`) the video width is `min(window width, window height × 16/9)` and `#player-with-settings`, with `#player-box-bgr` inside it, is that wide and centered. So the box around the video cannot simply get a background: it has no area beside the video.

Measured with `eaw01` and `video-size=max`:

| Window | Video | Sides | Below the video |
|---|---|---|---|
| 1920×950 | 1689×950 | 116px each | off screen |
| 1440×780 | 1387×780 | 27px each | off screen |
| 1280×900 | 1280×720 | none | 180px of navigation, settings and text |

The empty title above the video has no height, so the video starts at y=0. The CSS below was injected into the running page at 1920 and 1280 and looked as intended.

The archived change `2026-12-15-make-column-divider-noticeable` removed an earlier black background at the owner's request. That version painted the whole row, then a gradient on the left column. This request brings black back, limited to the video's own height.

## Goals / Non-Goals

**Goals:** nothing bright beside the picture; CSS only; no effect on layout metrics that `tstore.colSplit` reads.

**Non-Goals:** see proposal.md, "Out of scope".

## Decisions

1. **Black band, not a stretched video.** *Rejected:* width = window width (on 1920×950 the video would be 1080px tall, 130px of it off screen). *Rejected:* `object-fit: cover` or scaling the YouTube iframe (crops subtitles and controls).
2. **Paint from `#player-box-bgr` with a shadow spread:** `background: #000; box-shadow: 0 0 0 100vmax #000; clip-path: inset(0 -100vmax)`. The band is as tall as the player box and as wide as the window, adds no scroll overflow, takes no clicks and changes no size. *Rejected:* `width: 100vw` with a negative margin (includes the scrollbar, and `setLeftColWidth` sets the card width inline). *Rejected:* a background on `#left-column` (also covers the navigation and settings).
3. **Only when a video is shown:** `:has(#yt-video:not([hidden]), #html-video:not([hidden]))`, so an audio task with `video-size=max` and the loading state get no black strip.
4. **Pure `#000` in both themes**, written as a literal. It is a screen color and does not change with the theme, so no variable pair is needed. At night the page is already `#000` and nothing visible changes.

The rules go in the `#col-splitter` block of `task.html`, next to the other `#page-row.video-full` rules, inside `@media screen and (min-width: 701px)`, which also keeps them out of print.

## UI/UX

- **What and where:** a full-bleed black band behind the video in the full-width layout; `task.html` ~line 1461.
- **Skills:** a refinement of one existing state with no new controls, motion or copy, so no `ui-ux-pro-max`, `emil-design-eng` or `humanizer`. Run impeccable `polish` on the result.
- **States:** video shown → band; loading, no video, audio, two columns → no band. No hover, focus, active, disabled, error or empty states of its own.
- **Existing controls over the band:** the divider pill is already white and the ⋮ button uses `mix-blend-mode: difference`, so both read on black.
- **Mobile:** unchanged at 700px and less.
- **Night mode:** looks as it does now.
- **Reduced motion:** nothing moves; the band appears without a transition.
- **Accessibility:** decorative; no text sits on it, and the divider's focus ring is unchanged.
- **QA should check:** 1920×950, 1440×780, 1280×900 and 1280×500 in day and night; no horizontal scroll; the band ends at the video's bottom edge with no light or black sliver; the settings bar, open settings panel and text are on the normal page color; the ⋮ button and divider pill are visible; dragging back to two columns removes the band; `?m=` with an audio file has no band.

## Risks / Trade-offs

- [Owner asked earlier to remove black under the video] → this band is only as tall as the video; to revert, delete the rules.
- [In a tall window the light page still shows below the video] → it holds content the learner uses, not empty background; dimming it is out of scope.
- [An inline `<video>` can leave a few extra pixels under itself, showing as a black sliver] → check with an HTML video, and make the video `display: block` only if it does.
