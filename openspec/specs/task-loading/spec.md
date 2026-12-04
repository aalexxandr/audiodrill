# task-loading Specification

## Purpose

Describes how the Tasks page (`task.html`) finds and loads task content from URL parameters, in-repo files, external hosts, Firebase directories and `dir.info` episode metadata.

## Requirements

### Requirement: Task sources from URL parameters

`task.html` SHALL load a task from:
- `t` (or `tasklist`): a task URL; `//path` resolves to `https://drmedia.netlify.app/path`, `s2://` to `raw.githubusercontent.com/xlcalc/blog/main/`, and `gdoc:` to a Google Docs export
- `l`: a Base64-encoded task
- `txt`: plain text, where `-` means a space, `--` a hyphen and `~~` a new line, optionally prefixed by `xx/` for the language
- `m`: a media URL
- `u`: a Firebase directory key

With none of these it SHALL load `/tasklist/default.txt`.

#### Scenario: Default page
- **WHEN** `/task.html` is opened without task parameters
- **THEN** `/tasklist/default.txt` is loaded

#### Scenario: External task
- **WHEN** `/task.html?t=//en/voa.txt` is opened
- **THEN** the task is fetched from `https://drmedia.netlify.app/en/voa.txt`

#### Scenario: Text in the URL
- **WHEN** `/task.html?txt=de/Guten-Tag~~Wie-geht's` is opened
- **THEN** the language is set to `de` and two TTS lines, "Guten Tag" and "Wie geht's", are shown

#### Scenario: Unknown directory key
- **WHEN** `?u=<key>` matches no entry
- **THEN** a "Can't find <key>" alarm message is shown

### Requirement: Playback parameters from the URL

`task.html` SHALL read these playback settings from the URL, with defaults:
- `s` / `e`: start and end of the loop
- `c`: max cues, default 1
- `r`: repetitions, default 2; `0` means an infinite loop
- `speed`: speed list
- `pause`: pause factor, default 1.5
- `record`, `stt`, `lang`, `tlang`, `section`, `video-size`

#### Scenario: Infinite loop
- **WHEN** a task is opened with `r=0`
- **THEN** the fragment loops until it is stopped

### Requirement: Folder metadata and episode navigation

When a task's folder has a `dir.info` file, the page SHALL read it. Its `index-file:`, `first-episode:`, `last-episode:` and `episode-list:` keys SHALL enable previous/next episode navigation, except on the index file itself. `x-vars:` SHALL supply default task options, and `{txtN}` placeholders SHALL be replaced with the folder's values.

#### Scenario: Episode navigation
- **WHEN** a task is opened from a folder whose `dir.info` defines `episode-list:`
- **THEN** episode navigation is shown

#### Scenario: Missing dir.info
- **WHEN** a folder has no `dir.info`
- **THEN** the task loads normally, without episode navigation

### Requirement: Episode navigation content

The episode navigation SHALL show a "‹ Previous" and a "Next ›" control and, when the folder has an index file, an "All episodes" control. When the current episode's position and the total can be derived from `first-episode:`/`last-episode:` or `episode-list:`, it SHALL show "Episode N of M". A control with no target SHALL be shown as disabled and SHALL not navigate.

#### Scenario: Middle episode
- **WHEN** episode 2 of a folder with `first-episode: 1`, `last-episode: 3` and an index file is opened
- **THEN** the navigation reads "‹ Previous", "Episode 2 of 3", "Next ›" and "All episodes"

#### Scenario: First episode
- **WHEN** episode 1 of the same folder is opened
- **THEN** "‹ Previous" is shown disabled and does nothing when clicked, while "Next ›" and "All episodes" work

#### Scenario: No index file
- **WHEN** the folder's `dir.info` has no `index-file:`
- **THEN** no "All episodes" control is shown

### Requirement: Episode navigation uses links

Each enabled episode navigation control SHALL be a link to the target task's page URL. A plain click SHALL load the target task in place and add a history entry, as today. A click with a modifier key or the middle button, or "open in new tab", SHALL open the target URL in the usual browser way. The controls SHALL be reachable with the Tab key.

#### Scenario: Plain click
- **WHEN** the learner clicks "Next ›" on episode 2
- **THEN** episode 3 loads in place, the address bar shows its URL, and browser Back returns to episode 2

#### Scenario: Open in a new tab
- **WHEN** the learner Ctrl/⌘-clicks "Next ›"
- **THEN** episode 3 opens in a new tab and the current tab stays on episode 2

#### Scenario: Keyboard
- **WHEN** the learner tabs to "Next ›" and presses Enter
- **THEN** episode 3 loads

### Requirement: Episode navigation placement

On the Tasks page, at widths above 700px with the player column shown, the episode navigation SHALL sit directly under the video and stay with the sticky player. Otherwise (≤700px, or no player), it SHALL sit after the task content as a normal block, not overlaying the task text. Exactly one copy SHALL be visible at a time.

#### Scenario: Desktop with video
- **WHEN** an episode with a video is shown at 1440px width
- **THEN** the navigation is directly under the video and remains visible while the transcript scrolls

#### Scenario: Phone
- **WHEN** the same episode is shown at 375px width
- **THEN** the navigation is after the task content, and no navigation bar overlays the transcript

#### Scenario: Episode without media
- **WHEN** an episode with no media is shown at 1440px width
- **THEN** the navigation is after the task content

#### Scenario: Index page
- **WHEN** the folder's index file is opened
- **THEN** no episode navigation is shown in either place
