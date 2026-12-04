# Spec Delta

## ADDED Requirements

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
