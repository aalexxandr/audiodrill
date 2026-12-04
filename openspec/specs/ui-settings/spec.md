# ui-settings Specification

## Purpose

Describes the site-wide UI settings: night mode, the settings panel, persisted preferences, menus and hotkeys.

## Requirements

### Requirement: Night mode

The site SHALL offer a night mode, toggled by the Day/Night switch or Shift+F11 and forced by `?nightmode=1`. It SHALL be persisted in `localStorage.nightMode` and applied before first paint, so the page does not flash. Colors SHALL come from CSS variables that `:root.night-mode` redefines.

#### Scenario: Persisted night mode
- **WHEN** a user turns on night mode and reloads the page
- **THEN** the page renders in night mode from the first paint

### Requirement: Persisted preferences

User preferences SHALL be stored in camelCase localStorage keys and restored on load. These include the language (`langCode`), translation language, video width, speed factors, font size, picked voices, the TTS-on-click and dictionary-audio switches, and settings visibility.

#### Scenario: Speeds persist
- **WHEN** a user changes the speed list and later opens another task without a `speed` parameter
- **THEN** the stored speed list is used

### Requirement: Responsive layout

Pages SHALL work at mobile widths. At 700px and below, the Tasks page SHALL stack its columns, fix the player at the top, and show a compact top bar of icon buttons.

#### Scenario: Phone width
- **WHEN** the Tasks page is shown at 375px width
- **THEN** the player is fixed at the top and the task text is below it, with no horizontal overflow

### Requirement: Menus and footer

Pages SHALL provide the top menu (opened by the ⋮ button) and the shared footer with Activities, Info and About links and a Google Translate widget. On the Tasks page the menu SHALL list the page actions ("Play lines", "Settings", "Help") first and the site sections after a divider; other pages keep their order.

#### Scenario: Open top menu
- **WHEN** the ⋮ button is clicked
- **THEN** the top menu panel opens

#### Scenario: Tasks page grouping
- **WHEN** the menu is opened on the Tasks page
- **THEN** "Play lines", "Settings" and "Help" come first, then a divider, then "Home" through "Resources"

### Requirement: Settings panel closed by default

The Tasks page settings panel SHALL be closed on load unless the learner left it open. A task's `show-settings` option MUST NOT open it. `hide-settings` SHALL still close it.

#### Scenario: First visit to a series with show-settings
- **WHEN** a learner with no stored preference opens an episode whose x-vars include `show-settings`
- **THEN** the settings panel is closed

#### Scenario: Opened panel stays open
- **WHEN** the learner opens the panel and reloads
- **THEN** the panel is open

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

On screens wider than 700px, when a player is shown, the Tasks page SHALL present the player column and the task as two visually distinct areas. Each area SHALL use the Task page theme surfaces, and every color SHALL have a night-mode counterpart.

#### Scenario: Day mode
- **WHEN** an episode with a video is shown at 1440px width in day mode
- **THEN** the player column sits on a card, and the task text sits on a card, both distinct from the tinted page background

#### Scenario: Night mode
- **WHEN** the same page is shown in night mode
- **THEN** both areas use dark surfaces and no light panel remains
