# Spec Delta

## MODIFIED Requirements

### Requirement: Visible column divider
On screens wider than 700px with a player column, the Task page SHALL show a handle between the columns without hovering, in the theme colors of day and night mode. The handle SHALL be a small outlined pill, about 8px wide and 44px tall, without a fill, with a visible grip pattern in a muted theme color, so that it reads as a control without competing with the two cards. The pointer over it SHALL show a horizontal resize cursor. On hover, keyboard focus and while dragging, the handle SHALL highlight in the action color and a thin line (1px) SHALL show along the full height of the gap between the columns, running behind the handle so that no line shows inside it. Its grab area MUST be at least 16px wide. The handle SHALL stay in view when the page is scrolled.

The first time a learner sees the divider, the handle SHALL nudge sideways twice as a hint. The hint SHALL NOT play again after the learner has dragged the divider, used it from the keyboard, or seen the hint once. It SHALL NOT play when the learner prefers reduced motion, and it MUST NOT change the width of either column.

#### Scenario: Idle
- **WHEN** a task with video is shown on desktop
- **THEN** a small outlined handle with a grip pattern is visible between the player card and the text card, in a muted color, and no line is drawn along the gap

#### Scenario: Hover
- **WHEN** the pointer is over the divider
- **THEN** the cursor is a horizontal resize cursor, the handle is highlighted and a thin line shows along the full height of the gap

#### Scenario: Line behind the handle
- **WHEN** the line is shown while the pointer is over the divider
- **THEN** the line is visible above and below the handle and not inside the handle's outline

#### Scenario: Keyboard focus
- **WHEN** the divider receives keyboard focus
- **THEN** the handle is highlighted, the line shows, and a focus ring surrounds the handle

#### Scenario: First visit
- **WHEN** a learner who has never moved the divider opens a task with video on desktop
- **THEN** the handle nudges sideways twice and then rests, and both column widths stay as they were

#### Scenario: Later visits
- **WHEN** the same learner opens another task, or reloads
- **THEN** the handle does not move

#### Scenario: Already used
- **WHEN** a learner has dragged the divider before and opens a task
- **THEN** the handle does not move

#### Scenario: Reduced motion
- **WHEN** the learner prefers reduced motion and opens a task with video on desktop
- **THEN** the handle does not move and no line fades in or out

#### Scenario: Long task
- **WHEN** the learner scrolls to the end of a long task
- **THEN** the handle is still on screen

## ADDED Requirements

### Requirement: Full-width video layout
When the video takes the full page width (a `?m=` link, `video-size=max`, or the divider wrapped the text below it), the Task page SHALL show the whole video inside the window, with no part of it beyond the window's right edge, and SHALL NOT paint a black area behind or beside it. The settings bar and the task text below the video SHALL use the normal page colors of day and night mode and the same card styling as in two columns, and the menu button SHALL stay readable over the video and over the page. The divider SHALL be a small handle at the right edge of the video with a grab area of about 16×72px, and nothing SHALL be drawn along the rest of that edge. With a fine pointer the handle SHALL show at reduced strength while the pointer is over the video and at full strength on its own hover and on keyboard focus; on a touch screen it SHALL always be visible at reduced strength.

#### Scenario: Video inside the window
- **WHEN** a task opens full width at 1280px wide
- **THEN** the video starts at the left edge of the window and ends at its right edge, and the page has no horizontal scroll

#### Scenario: No black area
- **WHEN** a task opens full width in day or night mode
- **THEN** no black area is painted behind the video, the settings bar or the text card, and when the video is narrower than the window the sides show the normal page background

#### Scenario: Night mode
- **WHEN** the same task opens in night mode
- **THEN** the page around and below the video is the dark page color and the menu button is readable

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
