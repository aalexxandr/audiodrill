# vocab-translation Specification

## Purpose

Describes the word and selection tools: the chunk tooltip (speak, translate, Ask AI, search, add to vocabulary), translation, the user vocabulary and dictionary references.

## Requirements

### Requirement: Selection tooltip

Selecting a word or phrase in a task SHALL show a tooltip menu with actions to speak, translate, ask AI (opens a prompt URL template), search, and add to the vocabulary.

#### Scenario: Translate a selection
- **WHEN** the learner selects a phrase and chooses translate
- **THEN** a translation into the chosen target language is shown

### Requirement: Translation sources

Translation SHALL first use cached results, then the task's own vocabulary, then the MyMemory API. The target language SHALL be remembered (`translLangCode`). The site SHALL also offer outbound links to Google Translate, Bing and DeepL.

#### Scenario: Task vocabulary wins
- **WHEN** a selected word has an entry in the task's vocabulary
- **THEN** that entry is shown without calling an external service

### Requirement: User vocabulary

The learner SHALL be able to add words to a vocabulary list and view it.

#### Scenario: Add a word
- **WHEN** the learner chooses "add to vocab" on a selection
- **THEN** the word appears in the vocabulary list

### Requirement: Dictionary references

The Words page SHALL show references for a word or phrase from public sources, such as dictionaries, usage examples, images and YouGlish pronunciation clips.

#### Scenario: Look up a word
- **WHEN** `/words/?w=example` is opened
- **THEN** reference panels for "example" are shown
