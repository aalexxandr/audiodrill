# task-page-appearance Specification

## Purpose

Describes how the Task page presents its colors, cards and numbered playable lines in day and night mode.

## Requirements

### Requirement: Task page theme
The Task page SHALL show the player area and the text in cards, with an action color that is also used for the fill and border of gaps and dropdowns. Day mode SHALL use teal on a tinted background. Night mode SHALL use a pure black background, warm olive-gold text and sage-green headings, links and actions. Text MUST have a contrast of at least 4.5:1, and night body text at least 7:1 on black.

#### Scenario: Night mode
- **WHEN** the Task page is shown in night mode
- **THEN** the page and cards are black, text is olive-gold, headings and links are sage green, and no card, row, button or gap stays light or teal

#### Scenario: Night controls outside the cards
- **WHEN** the footer, the menu, the settings panel or a tooltip is shown in night mode
- **THEN** its labels and links are at least 4.5:1 against their background

#### Scenario: Gap feedback stays distinct
- **WHEN** a learner answers a gap correctly or wrongly
- **THEN** both the border and the text change to the correct or wrong color, so the answer differs from an unanswered gap

#### Scenario: Focused gap
- **WHEN** a gap or dropdown has keyboard focus
- **THEN** it has a visible outline in the action color

### Requirement: No header bar
The Task page SHALL NOT add a header or title bar above the player and the text.

#### Scenario: Top of the page
- **WHEN** a task is opened on a desktop screen
- **THEN** the cards start at the top of the window, with only the existing menu button in the corner

### Requirement: Numbered playable lines are rows
A line of task text that starts with a number and a dot, followed by a play or speak button, SHALL be shown as a row with the number and the button in their own columns and the text wrapping under itself. Other lines MUST look and behave as before.

#### Scenario: Wrapped line
- **WHEN** a numbered line is longer than the text width
- **THEN** its second visual line starts under the text, not under the number

#### Scenario: Line without a button
- **WHEN** a numbered line has no play or speak button
- **THEN** it is not turned into a row

#### Scenario: Speech and selection stay inside the line
- **WHEN** a learner uses a speak button or clicks a word in a row
- **THEN** the same text is spoken or selected as before, without text from the next line

### Requirement: Playing row highlight
While a fragment's cue is marked as playing, its row SHALL be highlighted and its button filled.

#### Scenario: Another cue
- **WHEN** a second cue is clicked
- **THEN** the highlight moves to the second row

#### Scenario: Stop
- **WHEN** playback is stopped with Escape
- **THEN** no row is highlighted

### Requirement: Play and pause glyphs
The play and pause glyphs of a cue button SHALL be centred in it, and switching between them MUST NOT move or resize the button or the text.

#### Scenario: Start playing
- **WHEN** a cue starts playing
- **THEN** the pause glyph is centred and nothing around the button shifts

### Requirement: Styled page blocks
The episode navigation, the overlay messages shown during playback, and the practice tips blocks under the text SHALL use the Task page theme in day and night mode. The episode navigation SHALL put "Previous" at the left, "Next" at the right, and the episode counter with "All episodes" between them. When the navigation under the video is narrower than its full labels need, the counter SHALL read "N / M" and the link SHALL read "All", and nothing MUST stick out of the player card.

#### Scenario: Overlay message
- **WHEN** a fragment plays and "Playing 1 of 2" appears
- **THEN** the message is a themed card with a working close button

#### Scenario: Narrowest player
- **WHEN** the learner drags the divider until the player column is 240px wide on episode 2 of 34
- **THEN** one row shows "‹ Previous", "2 / 34" above "All", and "Next ›", all inside the player card

#### Scenario: Wide enough again
- **WHEN** the learner widens the player column to 400px
- **THEN** the navigation reads "Episode 2 of 34" and "All episodes" again

### Requirement: Settings panel layout
The open settings panel SHALL show labels and controls as aligned rows in the Task page theme, in day and night mode, with "Looping" and "Pause" as cards. The set of settings, their order, ids and behavior MUST NOT change; the panel's close button is not a setting.

#### Scenario: Open panel
- **WHEN** the learner opens the settings panel
- **THEN** every control that was there before is present, themed and usable

### Requirement: Overlay countdown and close button
The overlay countdown SHALL be level with the message text, and the close button SHALL be at least 10px from the overlay's right edge, on desktop and phone.

#### Scenario: Repeat what you heard
- **WHEN** the "Repeat what you heard" overlay is shown
- **THEN** the countdown circle is level with the text and the close button is clear of the edge

### Requirement: Collapsible titles
On the Task page, clicking the title of a collapsible block SHALL do the same as clicking its arrow, without speaking the title, and hovering SHALL highlight the title and arrow together. Selecting title text MUST NOT toggle the block. Title and arrow SHALL share one hover surface that does not touch the content below.

#### Scenario: Click the title
- **WHEN** the learner clicks "More advanced vocabulary"
- **THEN** the block opens, and a second click closes it

### Requirement: Settings header
The settings arrow SHALL be at the right edge both when the panel is closed and when it is open. Clicking the header row SHALL open or close the panel, its hover background MUST stay inside the row, and the panel under the video SHALL have no separate × button.

#### Scenario: Open panel
- **WHEN** the learner opens the settings panel
- **THEN** the arrow stays at the right edge, and clicking the header row closes the panel and stores that choice

### Requirement: Input fields
Text entry fields on the Task page (own-text editor, media address, Text action, settings) SHALL share one themed style in day and night mode. Colors that a task sets in its markup are left alone.

#### Scenario: Start page
- **WHEN** the start page is shown
- **THEN** its fields and the "Start practicing" button use the theme

### Requirement: Matching cards
The player card and the text cards SHALL have the same 1px border and corner radius, with no second outer border.

#### Scenario: Two columns
- **WHEN** a task with video is shown on desktop
- **THEN** the left and right cards look alike

### Requirement: Quiet menu button
On the Task page the menu button SHALL be small and faint when idle and clearly visible on hover and keyboard focus, in day and night mode. On screens of 700px and less its tap target MUST be at least 32px.

#### Scenario: Idle
- **WHEN** the page is idle on desktop
- **THEN** the button is a small faint mark in the top right corner

#### Scenario: Keyboard focus
- **WHEN** the button receives keyboard focus
- **THEN** it is fully visible with a focus outline

### Requirement: Themed menu
The Task page menu SHALL be shown as a card in the Task page theme, fit inside the window and scroll if the window is too short. Hovered and focused items MUST be highlighted.

#### Scenario: Short phone screen
- **WHEN** the menu is opened on a screen lower than the list
- **THEN** every item can be reached by scrolling the menu

### Requirement: Themed settings sheet
The settings sheet opened over the Task page SHALL use the Task page theme in day and night mode, with labels of at least 4.5:1 contrast. Its settings and their behavior MUST NOT change.

#### Scenario: Night mode
- **WHEN** the sheet is opened in night mode
- **THEN** every label and control is readable and no part of it is light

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
