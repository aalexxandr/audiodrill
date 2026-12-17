# Spec Delta

## MODIFIED Requirements

### Requirement: Full-width video layout
When the video takes the full page width (a `?m=` link, `video-size=max`, or the divider wrapped the text below it), the Task page SHALL show the whole video inside the window, with no part of it beyond the window's right edge, on a black band as wide as the window and as tall as the video, in day and night mode. The settings bar and the task text below the video SHALL use the normal page colors of day and night mode and the same card styling as in two columns, and the menu button SHALL stay readable over the video and over the page. The divider SHALL be a small handle at the right edge of the video with a grab area of about 16×72px, and nothing SHALL be drawn along the rest of that edge. With a fine pointer the handle SHALL show at reduced strength while the pointer is over the video and at full strength on its own hover and on keyboard focus; on a touch screen it SHALL always be visible at reduced strength.

#### Scenario: Video inside the window
- **WHEN** a task opens full width at 1280px wide
- **THEN** the video starts at the left edge of the window and ends at its right edge, and the page has no horizontal scroll

#### Scenario: Black sides around a narrower video
- **WHEN** a video task opens full width in day mode in a 1920×950 window
- **THEN** the areas left and right of the video are black from its top to its bottom, and the page has no horizontal scroll

#### Scenario: No black area
- **WHEN** a task opens full width in day mode and is scrolled to the episode navigation, settings bar and text
- **THEN** no black area is painted behind or beside them, and they are on the normal page background

#### Scenario: Audio has no band
- **WHEN** an audio-only task or `?m=` link takes the full width
- **THEN** no black area is painted

#### Scenario: Back to two columns
- **WHEN** the learner drags the divider back to two columns
- **THEN** the black band is gone and the player sits on its card

#### Scenario: Night mode
- **WHEN** the same task opens in night mode
- **THEN** the page around and below the video is black or the dark page color and the menu button is readable

#### Scenario: Handle at rest over the video
- **WHEN** a mouse pointer is outside the video in the full-width layout
- **THEN** the handle is faint, or not shown, and no strip is drawn along the video's right edge

#### Scenario: Pointer over the video
- **WHEN** the pointer moves over the video
- **THEN** the handle shows at reduced strength, and on its own hover it is highlighted and the cursor is a horizontal resize cursor

#### Scenario: Small grab area
- **WHEN** the learner presses on the video's right edge 100px above or below the handle
- **THEN** nothing is dragged

#### Scenario: Touch screen
- **WHEN** the full-width layout is shown on a touch screen wider than 700px
- **THEN** the handle is visible without hovering, and a finger drag on it works
