# Spec Delta

## MODIFIED Requirements

### Requirement: Task page theme
The Task page SHALL show the player area and the text in cards, with an action color that is also used for the fill and border of gaps and dropdowns. Day mode SHALL use teal on a tinted background. Night mode SHALL use a pure black background, warm olive-gold text and sage-green headings, links and actions. Text MUST have a contrast of at least 4.5:1, and night body text at least 7:1 on black.

#### Scenario: Night mode
- **WHEN** the Task page is shown in night mode
- **THEN** the page and cards are black, text is olive-gold, headings and links are sage green, and no card, row, button or gap stays light or teal

#### Scenario: Night controls outside the cards
- **WHEN** the footer, the menu, the settings panel or a tooltip is shown in night mode
- **THEN** its labels and links are at least 4.5:1 against their background

#### Scenario: Gap feedback stays distinct
- **WHEN** a learner answers a gap correctly or wrongly
- **THEN** both the border and the text change to the correct or wrong color, so the answer differs from an unanswered gap

#### Scenario: Focused gap
- **WHEN** a gap or dropdown has keyboard focus
- **THEN** it has a visible outline in the action color
