# Spec Delta

## ADDED Requirements

### Requirement: Settings panel closed by default
The Tasks page settings panel SHALL be closed on load unless the learner left it open. A task's `show-settings` option MUST NOT open it. This replaces the `show-settings` rule of the `episode-page-layout` change.

#### Scenario: First visit to a series with show-settings
- **WHEN** a learner with no stored preference opens an episode whose x-vars include `show-settings`
- **THEN** the settings panel is closed

#### Scenario: Opened panel stays open
- **WHEN** the learner opens the panel and reloads
- **THEN** the panel is open
