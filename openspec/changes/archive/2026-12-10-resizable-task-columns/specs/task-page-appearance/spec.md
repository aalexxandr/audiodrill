# Spec Delta

## ADDED Requirements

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

## MODIFIED Requirements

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

## REMOVED Requirements

### Requirement: Visible video size controls
**Reason**: Replaced by the column divider.
**Migration**: Drag the divider between the columns.
