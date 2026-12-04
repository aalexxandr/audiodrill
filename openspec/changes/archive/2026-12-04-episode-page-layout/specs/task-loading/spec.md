# Spec Delta

## ADDED Requirements

### Requirement: Episode navigation content

The episode navigation SHALL show a "‹ Previous" and a "Next ›" control and, when the folder has an index file, an "All episodes" control. When the current episode's position and the total can be derived from `first-episode:`/`last-episode:` or `episode-list:`, it SHALL show "Episode N of M". A control with no target SHALL be shown as disabled and SHALL not navigate.

#### Scenario: Middle episode
- **WHEN** episode 2 of a folder with `first-episode: 1`, `last-episode: 3` and an index file is opened
- **THEN** the navigation reads "‹ Previous", "Episode 2 of 3", "Next ›" and "All episodes"

#### Scenario: First episode
- **WHEN** episode 1 of the same folder is opened
- **THEN** "‹ Previous" is shown disabled and does nothing when clicked, while "Next ›" and "All episodes" work

#### Scenario: No index file
- **WHEN** the folder's `dir.info` has no `index-file:`
- **THEN** no "All episodes" control is shown

### Requirement: Episode navigation uses links

Each enabled episode navigation control SHALL be a link to the target task's page URL. A plain click SHALL load the target task in place and add a history entry, as today. A click with a modifier key or the middle button, or "open in new tab", SHALL open the target URL in the usual browser way. The controls SHALL be reachable with the Tab key.

#### Scenario: Plain click
- **WHEN** the learner clicks "Next ›" on episode 2
- **THEN** episode 3 loads in place, the address bar shows its URL, and browser Back returns to episode 2

#### Scenario: Open in a new tab
- **WHEN** the learner Ctrl/⌘-clicks "Next ›"
- **THEN** episode 3 opens in a new tab and the current tab stays on episode 2

#### Scenario: Keyboard
- **WHEN** the learner tabs to "Next ›" and presses Enter
- **THEN** episode 3 loads

### Requirement: Episode navigation placement

On the Tasks page, at widths above 700px with the player column shown, the episode navigation SHALL sit directly under the video and stay with the sticky player. Otherwise (≤700px, or no player), it SHALL sit after the task content as a normal block, not overlaying the task text. Exactly one copy SHALL be visible at a time.

#### Scenario: Desktop with video
- **WHEN** an episode with a video is shown at 1440px width
- **THEN** the navigation is directly under the video and remains visible while the transcript scrolls

#### Scenario: Phone
- **WHEN** the same episode is shown at 375px width
- **THEN** the navigation is after the task content, and no navigation bar overlays the transcript

#### Scenario: Episode without media
- **WHEN** an episode with no media is shown at 1440px width
- **THEN** the navigation is after the task content

#### Scenario: Index page
- **WHEN** the folder's index file is opened
- **THEN** no episode navigation is shown in either place
