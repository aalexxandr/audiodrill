# Spec Delta

## MODIFIED Requirements

### Requirement: Column size limits
The player column MUST be at least 240px wide. The task column MUST be at least 360px wide beside the player; when the learner pushes the divider so far that it would be narrower, the task column SHALL move below the player instead (see "Text column wraps below the player"). A video MUST NOT become taller than 85% of the window height. These limits SHALL apply to dragging, to the keyboard, to sizes set by a task or URL (except full width), and when the window is resized. If both minimums cannot fit, the player column SHALL take 240px.

#### Scenario: Drag past the left limit
- **WHEN** the learner drags the divider to the left edge of the window
- **THEN** the player column stops at 240px

#### Scenario: Drag past the right limit
- **WHEN** the learner drags the divider to the right edge of a 1280×900 window on a video task
- **THEN** the task column moves below the player (see "Text column wraps below the player"); on an audio task the task column stops at 360px

#### Scenario: Drag a little past the right limit
- **WHEN** the learner drags the divider less than 40px beyond the width where the task column is 360px
- **THEN** the task column stays at 360px beside the player

#### Scenario: Window gets smaller
- **WHEN** the learner set a 900px player column and then narrows the window to 1000px
- **THEN** the player column shrinks so the task column keeps 360px, and it returns to 900px when the window is wide again

#### Scenario: Window is short
- **WHEN** the window is so short that 85% of its height limits the video before the task column reaches 360px
- **THEN** the player stops at that height limit and the task column stays beside it

## ADDED Requirements

### Requirement: Text column wraps below the player
On screens wider than 700px with a video, when the learner drags the divider at least 40px beyond the widest two-column position (the task column would be narrower than 360px), the Tasks page SHALL switch to the full-width player layout and show the task column below the player. Dragging the divider back to the left, or pressing Left on it, SHALL bring back two columns at the widest two-column width, or at the width the pointer asks for. Pressing Right on the divider at the widest two-column width SHALL also switch to the full-width layout. The state SHALL be remembered like any other width and re-fitted when the window changes. A task whose player cannot be full width (audio only) SHALL keep stopping at the limit.

#### Scenario: Drag the divider far right
- **WHEN** the learner drags the divider on a video task more than 40px beyond the widest two-column position and releases it
- **THEN** the video takes the full page width, the task text is below it on the normal page background, and the divider is a small handle at the right edge of the video

#### Scenario: Drag back
- **WHEN** the learner then drags the divider left
- **THEN** two columns return and the player follows the pointer

#### Scenario: Within the dead zone
- **WHEN** the learner drags the divider 20px beyond the widest two-column position and releases it
- **THEN** the two columns stay, with the task column at 360px

#### Scenario: Keyboard
- **WHEN** the divider has focus at the widest two-column width and the learner presses Right
- **THEN** the layout switches to the full-width video with the text below, and pressing Left returns to two columns

#### Scenario: Reload
- **WHEN** the learner leaves the page in the wrapped state and opens the task again at the same window size
- **THEN** the video is full width with the text below

#### Scenario: Reset
- **WHEN** the learner double-clicks the divider in the wrapped state
- **THEN** the player column returns to the task's own size beside the text

#### Scenario: Audio task
- **WHEN** the learner drags the divider far right on an audio task
- **THEN** the task column stops at 360px and does not wrap
