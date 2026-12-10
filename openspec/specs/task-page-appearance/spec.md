# task-page-appearance Specification

## Purpose

Describes how the Task page presents its colors, cards and numbered playable lines in day and night mode.

## Requirements

### Requirement: Task page theme
The Task page SHALL use a teal action color, also for the fill and border of gaps and dropdowns, on a tinted background with the player area and the text in cards. Day and night mode MUST both have their own values, and text MUST have a contrast of at least 4.5:1.

#### Scenario: Night mode
- **WHEN** the Task page is shown in night mode
- **THEN** no card, row, button or gap stays light, and text remains readable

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
On screens wider than 700px with a player column, the Task page SHALL show a grip between the columns without hovering, in the theme colors of day and night mode. The pointer over it SHALL show a horizontal resize cursor, and it SHALL highlight on hover, keyboard focus and while dragging. Its grab area MUST be at least 16px wide. The grip SHALL stay in view when the page is scrolled.

#### Scenario: Idle
- **WHEN** a task with video is shown on desktop
- **THEN** a grip is visible between the player card and the text card

#### Scenario: Hover
- **WHEN** the pointer is over the divider
- **THEN** the cursor is a horizontal resize cursor and the grip is highlighted

#### Scenario: Long task
- **WHEN** the learner scrolls to the end of a long task
- **THEN** the grip is still on screen
