# Spec Delta

## MODIFIED Requirements

### Requirement: Responsive layout

Pages SHALL work at mobile widths. At 700px and below, the Tasks page SHALL stack its columns, fix the player at the top, and show a compact top bar of icon buttons.

#### Scenario: Phone width
- **WHEN** the Tasks page is shown at 375px width
- **THEN** the player is fixed at the top and the task text is below it, with no horizontal overflow

#### Scenario: Smallest phone
- **WHEN** the start page or an episode is shown at 320px width and scrolled to the end
- **THEN** there is no horizontal overflow

## ADDED Requirements

### Requirement: Video leaves room for the task in landscape
At 700px wide or less and 500px high or less, the fixed video on the Tasks page MUST NOT be taller than 40% of the window height.

#### Scenario: Landscape phone
- **WHEN** an episode with a video is shown at 667×375
- **THEN** the video is at most 150px high and task lines are visible below it

#### Scenario: Portrait phone
- **WHEN** the same episode is shown at 375×667
- **THEN** the video has the same size as before

### Requirement: Long content stays within the screen
On the Tasks page, long links and words in a task, a long answer typed into a gap, and the line reader MUST NOT make the page wider than the screen.

#### Scenario: Long link
- **WHEN** the shadowing task is shown at 375px
- **THEN** its long links wrap and the page does not scroll sideways

#### Scenario: Long answer
- **WHEN** the learner types a 50-character answer into a gap at 375px
- **THEN** the gap is no wider than the text column and the page does not scroll sideways

#### Scenario: Line reader
- **WHEN** the line reader is open at 375px
- **THEN** its close button is on screen and the page does not scroll sideways

### Requirement: Settings are easy to tap
On screens of 700px and less, the lists in the Tasks page settings SHALL use text of at least 16px, and the voice test button, the section chevrons and the "Advanced settings" title SHALL each accept taps over at least 32×32px without looking larger.

#### Scenario: Pick a voice on a phone
- **WHEN** the learner taps the voice list at 375px
- **THEN** the list opens and its text is at least 16px, so the browser has no reason to zoom

#### Scenario: Voice test
- **WHEN** the learner taps 12px away from the centre of the voice test button
- **THEN** the voice test starts
