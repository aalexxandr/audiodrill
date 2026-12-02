# task-markup Specification

## Purpose

Describes the task markup language: the Markdown-like syntax plus custom tags used in task, tasklist and info files. The user-facing reference is `info/task-markup.txt`, and the developer reference is `docs/CONTENT_FORMATS.md`.

## Requirements

### Requirement: Inline formatting

The parser SHALL render `*bold*`, `~italic~`, `` `monospace` ``, `^^small caps^^`, `==highlight==`, headings `#` to `######`, and links `[text](URL)` and `<https://…>`.

#### Scenario: Bold and link
- **WHEN** a task contains `This is a *bold* [move](https://example.com).`
- **THEN** "bold" renders in bold and "move" renders as a link to example.com

### Requirement: Collapsible blocks

A line ending with `{{{` SHALL begin a collapsible block titled by the text before the braces, and `}}}` SHALL close it.

#### Scenario: Collapsed details
- **WHEN** a task contains `More details {{{` … `}}}`
- **THEN** "More details" is shown and the enclosed content can be expanded and collapsed

### Requirement: Text-to-speech markers

`<))` before a sentence SHALL add a play button that reads the sentence aloud. Text in brackets is not read. `<))[phrase]` SHALL read only the phrase, and `(lang: xx-XX)` after it SHALL pick the language. `<)[text]` SHALL show only the play button and hide the text.

#### Scenario: Word in another language
- **WHEN** a task contains `<))[café](lang: fr-FR)`
- **THEN** clicking its button speaks "café" with a French voice if one is available

### Requirement: Media and images

`{{audio: URL}}` and `{{video: URL}}` SHALL embed a player (YouTube URLs use the YouTube player), and `{{img: URL left|center|right}}` SHALL embed an aligned image.

#### Scenario: YouTube video
- **WHEN** a task contains `{{video: https://youtu.be/<id>}}`
- **THEN** the YouTube video is embedded

### Requirement: Task options and sections

`<x-vars …>` attributes SHALL set task options (e.g. `lang`, `speed`, `r`, `video-size`, `task-title`, `doc-title`, `yt-id`, `audio`, `startmedia`, `no-practice-tips`, `show-settings`). URL parameters of the same name SHALL override them where both exist. `:lang:xx` SHALL set the task language. `:section: <lang>` SHALL split the task into sections, where a token of 2-3 characters or `pinyin` is taken as the section language.

#### Scenario: URL overrides x-vars
- **WHEN** a task declares `<x-vars speed="1, 0.8">` and is opened with `&speed=0.5`
- **THEN** the speed list from the URL is used

### Requirement: Backward compatibility of markup

Changes to the parser SHALL NOT change how existing valid markup renders, because most tasks are hosted outside this repository.

#### Scenario: Existing reference renders unchanged
- **WHEN** `/task.html?t=/info/task-markup.txt` is opened after a parser change
- **THEN** every example renders as it did before the change
