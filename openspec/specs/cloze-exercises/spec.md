# cloze-exercises Specification

## Purpose

Describes the gap-fill and dropdown exercises created from `[[…]]` markup on the Tasks page.

## Requirements

### Requirement: Gaps

`[[answer]]` SHALL render a text input sized to fit the answer. `[[answer => hint]]` SHALL show the hint as the starting text. Alternative accepted answers SHALL be separated by `\` or `/`.

#### Scenario: Correct answer
- **WHEN** the learner types the expected answer in a gap
- **THEN** the gap is marked correct and its text is normalised to the reference answer

#### Scenario: Alternative answer
- **WHEN** a gap is `[[colour/color]]` and the learner types "color"
- **THEN** the gap is marked correct

### Requirement: Dropdowns

`[[opt1|**correct|opt3]]` SHALL render a dropdown list with the options. The option marked `**` is the correct one, and the marker SHALL NOT be shown.

#### Scenario: Choosing an option
- **WHEN** the learner picks the option marked `**`
- **THEN** the dropdown is marked correct

### Requirement: Viewing answers

The page SHALL let the learner reveal the answers for all gaps and dropdowns.

#### Scenario: Reveal answers
- **WHEN** the learner chooses to view the answers
- **THEN** every gap and dropdown shows its correct answer
