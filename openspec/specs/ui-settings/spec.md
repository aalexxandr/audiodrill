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

Pages SHALL provide the top menu (opened by the ⋮ button) and the shared footer with Activities, Info and About links and a Google Translate widget.

#### Scenario: Open top menu
- **WHEN** the ⋮ button is clicked
- **THEN** the green top menu panel opens
