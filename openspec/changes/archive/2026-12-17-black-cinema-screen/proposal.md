# Proposal

## Why

In the full-width ("cinema") layout the video is usually narrower than the window, because it must fit the window height. In day mode that leaves bright strips at both sides of the picture, which distract from watching. The original idea of this layout was a dark surrounding; the Task page redesign dropped it.

## What Changes

- In the full-width layout the video sits on a black screen band: the full window width, exactly as tall as the video, in day and night mode.
- Only the band is black. The episode navigation, settings bar and task text below it keep the normal page colors.
- The video keeps its current size and position. It is not stretched or cropped.
- No band for audio (there is no picture to frame), in the two-column layout, or on screens 700px wide and less.
- This reverses the "no black area behind or beside the video" rule of the full-width layout.

Why a black band and not a wider video: a YouTube frame cannot be cropped, so filling the window width on a wide screen would make the video taller than the window and cut off its controls and burned-in subtitles.

Out of scope:

- Dimming or hiding the settings bar, episode navigation or text ("lights off"), and pushing them below the fold.
- A toggle for the band.
- Changes to the video size limits, the divider behaviour, browser or YouTube fullscreen, and the phone layout.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `task-page-appearance`: "Full-width video layout" now requires a black band behind the video instead of forbidding any black area.

## Impact

- `task.html`: a few CSS rules in the column divider block. No JavaScript or markup change.
- `docs/DESIGN.md` (column divider row) and `docs/TASK_PAGE_TESTS.md` (TP-SET-19 expected result).
- No shared `parts/*.js` file or `parts/shared.css` is touched.
- No new dependency or CDN.
