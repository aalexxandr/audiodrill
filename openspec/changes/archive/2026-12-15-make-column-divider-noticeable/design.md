# Design

## Context

`#col-splitter` sits in `#page-row` between `#left-column` and `#rightColumn` (`task.html` markup ~line 3291, CSS ~line 1436, logic in `tstore.colSplit` ~line 3922). It is a 16px transparent gutter with an inner `.col-grip`: 4×40px, `--color-5aaea4-2f7d73`, sticky at the vertical middle of the window. It turns teal on hover, focus and drag, and a 2px line shows only while dragging. See `openspec/specs/task-page-appearance` ("Visible column divider") and the archived `resizable-task-columns` design for why the gutter is transparent (no permanent full-height line, so the two cards stay the main shapes).

The customer proposed a notch at the top or a vertical handle on the left border of the right column. The second one is what exists. The first one is not needed. What failed is recognition: a thin pale bar looks like a decoration.

## Goals / Non-Goals

**Goals:** a learner who has never seen the divider notices it within a few seconds and understands that it can be dragged. No change to how resizing works.

**Non-Goals:** new resize behavior, a second handle, onboarding UI, changes to limits or storage of the width.

## Decisions

1. **One handle, a quiet one.** Keep `#col-splitter` and `.col-grip`; restyle `.col-grip` only. Size 8×44px, radius 4px, no fill (transparent), 1px border and three dots in `--color-5aaea4-2f7d73` (the color the old bar had). On hover and focus the border and the dots turn to `--color-0f766e-2dd4bf`. Dots are a CSS `radial-gradient` background (no image, no icon library). A small outlined pill with a dotted ridge still reads as a handle, and it no longer competes with the two cards. The first build (10×56px, tinted fill, teal dots at rest) was too loud, which the owner confirmed on review.
   *Rejected:* a second "notch" at the top (the customer's first idea). Two controls for one action add noise and a second state to keep in sync, and a notch at the top scrolls away on a long task while the sticky handle stays in view. *Rejected:* arrow icons "‹ ›" on the handle: more visual noise than a ridge with a resize cursor, and they suggest a click action.

2. **A full-height line on hover and focus, not only on drag.** Reuse the existing `#col-splitter.dragging::after` rule (2px, `--color-0f766e-2dd4bf`, centered in the gutter) and also apply it on `:hover` (inside the same `hover: hover and pointer: fine` query) and `:focus-visible`. The line is 1px (was 2px) at 60% opacity (`opacity: .6`), and it fades in over 120ms. At rest there is no line, so the cards stay the main shapes; while dragging it is fully opaque. This is how the "handle on the left border of the right column" idea reads: the whole edge lights up when the pointer is near.

3. **A one-time hint, run from `tstore.colSplit`.** A function `hint()` runs the first time `apply()` finishes with the divider displayed (`bar.offsetParent` is not null, so not on phones and not when the column is hidden). It plays only when `localStorage.splitHintSeen` and `splitWidth` are both absent. It animates `.col-grip` with the Web Animations API: `translateX` 0 → 4px → 0, twice, 700ms in total, `ease-in-out`. It then writes `splitHintSeen=1`. A drag end, a key step or a reset also writes `splitHintSeen=1`, so the hint never shows to someone who already found the divider. With `prefers-reduced-motion: reduce` it does nothing and writes nothing.
   Why this works: the movement is the one thing that draws the eye on a still page, and sideways motion on a vertical bar says "this moves sideways". It runs once per browser, so it does not nag.
   *Rejected:* pulsing or glowing on every load (nags and distracts from the listening loop). *Rejected:* a toast "You can drag the divider" (copy to maintain, covers content, and the core loop must not get extra steps). *Rejected:* `sessionStorage` (the hint would return in every new tab).
   The hint animates only the inner grip. The `#col-splitter` box does not move, so its measured position, limits and the scripted drag test do not change.

4. **Wrap by switching to the existing full-width layout.** The page already has a state where the text goes below the player: `setLeftColWidth(lw)` with `lw >= getMaxVideoWidth()` sets `#page-row.video-full`, removes the player card and lays the divider over the video's right edge. The old Larger button reached it; the divider cannot, because `limits()` caps the width at `getMaxVideoWidth() - 1` and at "row − 360". So the wrap is a gesture into that state, not a new layout.
   - **Drag:** in `onpointermove`, compute the raw width from the pointer (as now). If the width limit that binds is the 360px one (not the 85%-of-height cap) and the raw width is at least `WRAP_AT = 40`px beyond `limits().max`, call `split.apply(getMaxVideoWidth(), true)`. Otherwise call `split.set(raw)` as now. Because the decision uses the pointer and not the divider's position, moving back left leaves the wrap at the same point and nothing flickers. The 40px dead zone stops an accidental wrap when someone drags to the edge of the limit.
   - **Back:** `leaveFullWidth()` already exists and is called when a drag or key press starts. In the new drag logic it is called whenever the raw width falls under the wrap threshold.
   - **Keyboard:** Right at the widest two-column width calls `apply(getMaxVideoWidth(), true)`; Left from the wrapped state does what `leaveFullWidth()` does (the widest two-column width). End still goes to the widest two-column width and Home to 240.
   - **Saved:** `save()` stores `players.videoWidth`, which is the full width in the wrapped state. `setVideoSize` already lets a width at full size pass the clamp ("unless the result is full width"), so a reload restores the wrap; on a narrower window the saved value is re-clamped by the existing code. To verify in the apply phase rather than assume.
   - **Audio:** the full-width layout is a video layout (`getMaxVideoWidth` is the video width). If audio has no such state, the wrap is skipped there and audio keeps stopping at the limit, as in the spec.
   - **Height cap:** when `0.85 × height × 16/9` is what limits the video, dragging further just stops. A wrap there would make the video taller than the cap.
   - **Window resize:** unchanged. `refit` skips the wrapped state, and the player column shrinks first in the two-column state.
   *Rejected:* letting flex wrap happen by removing `flex-wrap: nowrap` beside the divider (the text would jump under the player at an arbitrary width, with the player left at a partial width and its card, and the divider would have nowhere to be). *Rejected:* a new "stacked" mode with a partial-width player (new layout to design and test, when the full-width one exists and is covered by `?m=` cases). *Rejected:* wrapping with no dead zone (every drag to the limit would flip the page).

5. **Two-column hit area and layout unchanged.** The gutter stays 16px, so no column width, limit or test number changes. The 8px pill sits in the middle with 4px each side. On `pointer: coarse` the 32px `::before` touch area stays.

6. **Idle visibility in night mode.** The pill uses `--color-5aaea4-2f7d73`, which has a night value (`#2f7d73`). It is meant to be quiet; the one-time hint (decision 3) is what draws the eye the first time. If the pill cannot be found at all in a screenshot, raise only the dots to `--color-0f766e-2dd4bf`; this is a value change, not a new variable.

7. **The full-width layout looks like the rest of the page.** Today `setLeftColWidth` paints the whole `#page-row` black with inline styles (`page-row.style.backgroundColor`, the `.main-page` margin, the ⋮ button background), so the black spreads behind the settings bar and the text card, and the page looks like a black sheet with a white card on it. The change keeps the layout (`video-full`, no card around the video, text below, same entry points: `?m=`, `video-size=max`, the wrap) and changes only how it is painted:
   - **No black page element.** The first build drew a black band behind the video (a gradient on `#left-column`). The owner asked to remove the black under the video, so the band goes (see decision 9). The row has no background, and neither has the left column. What is left is the video's own black frame. When the video is narrower than the window (a wide, short window), the sides show the normal page background.
   - **Settings and text as in two columns.** The settings bar and the task card use their normal styling and width (the text card keeps its max width of about 900px and is centered), on the normal page background.
   - **The ⋮ menu button** stays in the top right corner. It keeps the translucent button styling it has on the page; the inline black background goes. It uses `mix-blend-mode: difference` with white text, so it reads over the video and over the page when the page is scrolled (it is `position: fixed`).
   - **The inline styles are replaced by a class.** The inline writes in `setLeftColWidth` become the `video-full` class rules in CSS, so day and night mode, `print` and reset need no JS. `no-card` stays.
   *Rejected:* a band only as wide as the video with rounded corners (a card in disguise; two looks for one state, and the video stays smaller than the window). *Rejected:* a black page with lighter cards (the current look, which the owner calls ugly). *Rejected:* putting the settings panel inside the black band (it has light controls, and the band should hold the video only).

8. **The divider in the full-width layout is a handle, not an edge.** Now the divider box is 16px wide and as tall as the video and lies over the video's right edge, so the whole edge reads as a drag zone. In `video-full`:
   - the box shrinks to the handle's own area, about 16×72px, centered vertically on the video (a `top` and `height` calc from the video height, as today's `height: min(56.25vw, 100vh)` rule, scaled to 72px), at the right edge, with `z-index: 4` as now;
   - nothing is drawn along the edge; the hover line (decision 2) is not shown here, because there is no gutter to light up;
   - with a fine pointer the handle shows at 35% opacity while the pointer is over the video (`#left-column:hover`) and at full strength on hover of the handle itself and on keyboard focus; with a coarse pointer it is always visible at 35%, since there is no hover;
   - keyboard, double-click, Enter and drag behave as they do in two columns.
   *Rejected:* a handle that hides completely until hover (hover-only UI needs a tap alternative, and a learner in the wrapped state must be able to find the way back). *Rejected:* a bottom bar under the video with a "two columns" button (a new control in the core area; the handle already does it). *Rejected:* keeping the full-height strip (the owner finds it ugly).

9. **The video must fit inside the window, and the band goes.** Measured on 2026-12-15 at 1280px: `#player-with-settings` gets an inline width of 1280px from `setLeftColWidth`, but the shared rule `#player-with-settings {max-width: 75vw; max-width: 90vw}` caps the card at 1152px and the flex centering puts it at x=64, while `#yt-video` inside keeps its inline 1280px. The video therefore starts at x=64 and its last 64px lie beyond the window's right edge (page `scrollWidth` 1344). It is the cause of the old Q23 and Q27, and the wrap made it easy to reach. Fix in CSS, only in the full-width layout: `#page-row.video-full #player-with-settings {max-width: none}` (the card is the video's width and is centered). Then the band rule (`#left-column` background gradient) is deleted, with its comments. The ⋮ button keeps `mix-blend-mode: difference`, which reads on both the video and the page.
   *Rejected:* keeping a black band but aligning it to the video (the owner wants no black under the video). *Rejected:* changing the shared `max-width: 90vw` rule (it applies to the two-column card and phones; the change is for cinema only).

10. **The line goes behind the pill.** The 1px hover line (decision 2) is drawn along the whole gutter, and the quiet pill has no fill, so the line shows through the oval. The pill gets `background-color: var(--color-f0fdfa-0d1117)`, the page color, which is what lies behind the gutter in day and night. At rest nothing changes to the eye. The line then runs above and below the pill. In the full-width layout the pill sits over the video and has no line, so there `background-color: transparent`.

## UI/UX

Mode: Operate. A refinement of `docs/DESIGN.md`, not a redesign. No `PRODUCT.md`; the existing implementation is the authority. The routed skills (impeccable `polish`, emil-design-eng for the hint, `review-animations`) run in the apply phase on the finished result, because the design depends on seeing the pill in both themes.

**Where:** `.col-grip` rules in the `#col-splitter` block, `task.html` ~lines 1465–1520; the full-width divider rule at ~line 1456; the black-background lines of `setLeftColWidth` at ~3866. Logic in `tstore.colSplit`, next to `init`.

**Reuses:** `--color-e3f4f1-12332f`, `--color-5aaea4-2f7d73`, `--color-0f766e-2dd4bf`. No new color variables, fonts or images.

| State | Appearance |
|---|---|
| Default | 8×44px outlined pill, no fill, muted border and three muted dots; no line |
| Hover (fine pointer) | border and dots turn to the action color; 1px line at 60% fades in along the gutter; cursor `col-resize` |
| Focus-visible | same as hover, plus the existing 2px outline with 2px offset |
| Active / dragging | same as hover, line fully opaque, cursor held page-wide (unchanged) |
| Wrapped (cinema) | the video alone at full width, fully inside the window, no black behind it; normal page colors around and below it; the handle at the video's right edge at 35% (shown while the pointer is over the video, always on touch), full on its own hover and focus; text below as in two columns |
| Hint | grip moves ±4px twice, 700ms, once per browser |
| Disabled, loading, error, empty | none: the divider is hidden whenever the column is |

**Motion:** `opacity` and `background-color` / `border-color` 120ms ease for the line and the pill (under the 200ms limit); the hint is a WAAPI animation on `transform`. `@media (prefers-reduced-motion: reduce)` sets the transitions to none and skips the hint.

**Mobile and night:** hidden at 700px and less, as before (the phone layout of a video, with its own black player strip, is not touched). The page around the video uses theme variables in night mode (the dark page color). On touch screens above 700px the hint plays too and the 32px touch area stays. Night colors come from the variables.

**Accessibility:** the element keeps `role="separator"`, `tabindex`, `aria-*` and the label. The hint does not move focus and is not announced. Contrast of the pill border against the page: check at 3:1 in both themes (WCAG non-text contrast) and adjust per decision 6 if it fails.

**Copy:** unchanged: `title="Drag to resize. Double-click to reset."`, `aria-label="Resize the player and text columns"`. No new text, so `humanizer` has nothing to rewrite.

**QA should look at:** the cinema layout in day and night: the video's right edge is inside the window (`scrollWidth` equals the window width, no 64px offset), no black band anywhere behind or beside the video, the settings bar and the text card on the normal page background, the ⋮ button readable over the video and over the page; the line along the gutter runs behind the pill (no line visible inside the oval); `?m=` and `video-size=max` look the same as the wrapped state; the handle at 35% only over the video with a mouse, always visible on a touch screen, full on hover and focus, the grab area about 16×72px (clicking the video's right edge 100px above the handle does not drag); the wrap: drag 20px past the limit (stays), 60px past (wraps), drag back (two columns, no flicker), Right and Left on the keyboard, reload in the wrapped state, double-click reset from it, audio task (no wrap), a short window (height cap, no wrap), the divider over a dark video frame; the pill in day and night on both cards at 1280 and 1920px; the hint on a clean profile (once, then never on reload or on another task); no hint after a drag or with reduced motion; the line on hover and focus and nothing at rest; full-width `?m=` view (the handle lies over the video's right edge and must still be visible against video); touch screen above 700px; no change to drag distance, limits or `splitWidth`.

## Risks / Trade-offs

- The pill may now compete with the cards for attention → keep it 10px wide and the line hidden at rest; judge by screenshot in the polish step.
- The hint may fire while the layout is still settling (the player resizes after the media loads) → trigger it from the end of `apply()` and delay it by one `requestAnimationFrame` after the display check; test on `main.txt` (YouTube) and `plain.txt`.
- The hint writes a new localStorage key on first view. `index.html` redirects to the Tasks app when any localStorage exists, but the Task page already writes `videoWidth` on load, so the behavior of the landing page does not change.
- With the band gone, the handle sits directly on the video frame (white, faint over the video) and the ⋮ button over the video or the page background; check both on a bright frame. A muted pill at 45% may disappear → the outline and dots are drawn in a light-enough color there; check it on a dark video frame and raise the idle opacity to 50% if it cannot be found. The wrap is the learner's own action and the handle is the way back, so it must stay findable.
- Moving the black from `#page-row` to the left column touches the layout of the full-width mode (the settings bar, the `.main-page` margin and the ⋮ button were all positioned against the black row). Every full-width task and `?m=` link must be walked on desktop; phones are unchanged.
- The player controls (`#player-with-settings` in `no-card` mode) may still assume a black parent for their colors → check the title and the controls under the video.

- The wrap and the hint can meet: if the first thing a learner does is wrap, `splitHintSeen` is set by the drag end like any drag.
- A saved wrapped state opened on a smaller window than it was saved on restores the full-width layout at that window's width (the saved pixel value is not used, or the video would be cut off); and while the window changes in the full-width layout `refit` keeps the video at the window's width → verified at 1000, 900, 1100 and 1500px.

## Migration Plan

Static deploy. Rollback is a revert; a leftover `splitHintSeen` key is ignored by older code.
