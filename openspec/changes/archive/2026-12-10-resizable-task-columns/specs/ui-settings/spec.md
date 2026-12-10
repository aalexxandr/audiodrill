# Spec Delta

## ADDED Requirements

### Requirement: Resizable columns
On screens wider than 700px, when the player column is shown, the Tasks page SHALL provide a divider between the player column and the task column that the learner can drag to any width within the limits. Both columns SHALL follow the pointer while dragging. While the divider is shown beside the player column, the task column SHALL fill the remaining page width.

#### Scenario: Wide screen
- **WHEN** a task with a player opens at 1920px
- **THEN** the two columns fill the page, and dragging the divider 50px left makes the player 50px narrower

#### Scenario: Drag to the right
- **WHEN** the learner drags the divider 200px to the right
- **THEN** the player column is 200px wider, the video grows with it, and the task column is narrower

#### Scenario: Pointer over the video
- **WHEN** the learner drags the divider across a YouTube video and releases it there
- **THEN** the columns follow the pointer the whole way and the drag ends on release

#### Scenario: Audio task
- **WHEN** a task with an audio file is shown at 1280px
- **THEN** the divider is shown and resizes the columns

#### Scenario: No player column
- **WHEN** a task has no media, or `video-size=-1`, or its media sits inside the task text only
- **THEN** no divider is shown

#### Scenario: Phone
- **WHEN** the page is 700px wide or less
- **THEN** no divider is shown and the columns are stacked

#### Scenario: Full-width video
- **WHEN** the video takes the full page width, as with a `?m=` link and no remembered width
- **THEN** the divider sits at the right edge of the video, and dragging it left brings back two columns

### Requirement: Column size limits
The player column MUST be at least 240px wide and the task column at least 360px wide. A video MUST NOT become taller than 85% of the window height. These limits SHALL apply to dragging, to the keyboard, to sizes set by a task or URL (except full width), and when the window is resized. If both minimums cannot fit, the player column SHALL take 240px.

#### Scenario: Drag past the left limit
- **WHEN** the learner drags the divider to the left edge of the window
- **THEN** the player column stops at 240px

#### Scenario: Drag past the right limit
- **WHEN** the learner drags the divider to the right edge of a 1280×900 window
- **THEN** the task column stops at 360px

#### Scenario: Window gets smaller
- **WHEN** the learner set a 900px player column and then narrows the window to 1000px
- **THEN** the player column shrinks so the task column keeps 360px, and it returns to 900px when the window is wide again

### Requirement: Column width is remembered
The Tasks page SHALL remember the width the learner set with the divider and apply it, within the limits, to later tasks and visits. A `video-size` URL parameter SHALL take priority over it, and it SHALL take priority over the task's own `video-size`. A value that hides the player column SHALL still hide it. Double-clicking the divider SHALL forget the width and return to the task's own size.

#### Scenario: Reload
- **WHEN** the learner sets the player column to 600px and reloads
- **THEN** the player column is 600px wide

#### Scenario: URL wins
- **WHEN** the learner has a remembered width of 600px and opens a link with `video-size=300`
- **THEN** the player column is 300px wide and the remembered width is kept

#### Scenario: Reset
- **WHEN** the learner double-clicks the divider on a task without a `video-size`
- **THEN** the player column returns to 400px and stays so after a reload

### Requirement: Divider from the keyboard
The divider SHALL be reachable with Tab and announced as a separator with its current, smallest and largest width. Left and Right arrows SHALL move it by 20px, by 100px with Shift; Home and End SHALL go to the limits; Enter SHALL reset it. These keys MUST NOT trigger other page hotkeys or scroll the page.

#### Scenario: Arrow key
- **WHEN** the divider has focus and the learner presses Right
- **THEN** the player column becomes 20px wider and the width is remembered

## MODIFIED Requirements

### Requirement: Video size in percent is height-capped

When the video size is given in percent (for example `video-size=50%`), the Tasks page SHALL set the video width to that share of the available width. It SHALL then reduce the width if needed, so that the video is no taller than 55% of the window height. Pixel values, legacy `0`/`1`/`2`, `min`, `max`, `smaller` and `bigger` SHALL behave as before, within the column size limits. A width the learner set with the divider takes priority, as described in "Column width is remembered".

#### Scenario: Half width on a wide screen
- **WHEN** an episode with `video-size=50%` opens at 1440×900 and no width is remembered
- **THEN** the video is about half of the page width and the task text column takes the rest

#### Scenario: Short window
- **WHEN** an episode with `video-size=50%` opens at 1280×600 and no width is remembered
- **THEN** the video height is at most 330px (55% of 600)

#### Scenario: Pixel value unchanged
- **WHEN** a task is opened with `video-size=300`
- **THEN** the video is 300px wide, as before

### Requirement: Persisted preferences

User preferences SHALL be stored in camelCase localStorage keys and restored on load. These include the language (`langCode`), translation language, video width, the column width set with the divider, speed factors, font size, picked voices, the TTS-on-click and dictionary-audio switches, and settings visibility.

#### Scenario: Speeds persist
- **WHEN** a user changes the speed list and later opens another task without a `speed` parameter
- **THEN** the stored speed list is used

## REMOVED Requirements

### Requirement: Half-size video control
**Reason**: The size buttons are replaced by the column divider.
**Migration**: Drag the divider. `video-size=50%` in tasks and URLs keeps working.
