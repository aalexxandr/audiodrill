# Spec Delta

## ADDED Requirements

### Requirement: Settings panel visibility respects the learner

The Tasks page settings panel SHALL open on load when the learner left it open or when the task's options include `show-settings` and the learner has never closed the panel. Once the learner closes the panel, it SHALL stay closed on later loads, even for tasks or folders whose options include `show-settings`, until the learner opens it again. `hide-settings` SHALL still close it.

#### Scenario: First visit to a series with show-settings
- **WHEN** a learner with no stored settings preference opens an episode whose `dir.info` x-vars include `show-settings`
- **THEN** the settings panel is open

#### Scenario: Closed panel stays closed across episodes
- **WHEN** the learner closes the settings panel and then opens the next episode of the same series, whose x-vars include `show-settings`
- **THEN** the settings panel is closed and the "Settings" tag is shown

#### Scenario: Reopened panel stays open
- **WHEN** the learner opens the settings panel again and reloads the page
- **THEN** the settings panel is open

#### Scenario: hide-settings still wins
- **WHEN** a task's options include `hide-settings`
- **THEN** the settings panel is closed after load

### Requirement: Video size in percent is height-capped

When the video size is given in percent (for example `video-size=50%`), the Tasks page SHALL set the video width to that share of the available width. It SHALL then reduce the width if needed, so that the video is no taller than 55% of the window height. Pixel values, legacy `0`/`1`/`2`, `min`, `max`, `smaller` and `bigger` SHALL behave as before.

#### Scenario: Half width on a wide screen
- **WHEN** an episode with `video-size=50%` opens at 1440×900
- **THEN** the video is about half of the page width and the task text column takes the rest

#### Scenario: Short window
- **WHEN** an episode with `video-size=50%` opens at 1280×600
- **THEN** the video height is at most 330px (55% of 600)

#### Scenario: Pixel value unchanged
- **WHEN** a task is opened with `video-size=300`
- **THEN** the video is 300px wide, as before

### Requirement: Half-size video control

The video resizer on the Tasks page SHALL offer a "half" control in addition to "smaller" and "bigger". The "half" control SHALL set the video to 50% under the same height cap.

#### Scenario: Half control
- **WHEN** the learner uses the "half" control of the video resizer
- **THEN** the video takes about half of the page width, capped at 55% of the window height

### Requirement: Two work areas on the Tasks page

On screens wider than 700px, when a player is shown, the Tasks page SHALL present the player column and the task as two visually distinct areas. Each area SHALL use the existing brand-green surfaces, and every color SHALL have a night-mode counterpart.

#### Scenario: Day mode
- **WHEN** an episode with a video is shown at 1440px width in day mode
- **THEN** the player column sits on a light green card surface, and the task box has a visible light tint, distinct from the page background

#### Scenario: Night mode
- **WHEN** the same page is shown in night mode
- **THEN** both areas use dark surfaces and no light panel remains
