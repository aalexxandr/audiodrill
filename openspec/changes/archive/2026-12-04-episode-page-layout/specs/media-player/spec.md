# Spec Delta

## ADDED Requirements

### Requirement: Playing cue is visibly marked

While a cue's fragment is playing, its cue button SHALL be marked with a brand-green fill in addition to the pause glyph, in day and night mode. The mark SHALL be removed when playback of that cue stops or another cue starts. The mark SHALL not rely on motion; with reduced motion it SHALL appear without a transition.

#### Scenario: Cue playing
- **WHEN** the learner clicks a line's ▷ and the fragment plays
- **THEN** that cue button shows the pause glyph on a green fill

#### Scenario: Switch cue
- **WHEN** another cue is clicked while the first plays
- **THEN** only the new cue button is marked

#### Scenario: Stop
- **WHEN** playback is stopped with Escape
- **THEN** no cue button is marked
