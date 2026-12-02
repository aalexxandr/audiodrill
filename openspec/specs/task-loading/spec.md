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
