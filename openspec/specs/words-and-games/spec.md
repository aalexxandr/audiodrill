# words-and-games Specification

## Purpose

Describes the Words page (`/words/`) modes and the voice games, including the embeddable game (`embed.html`).

## Requirements

### Requirement: Words page modes

`/words/` SHALL choose its mode from the URL: `game` (with `url`) for a voice game, `shadow-read` for shadow reading, `tts-read` for the TTS reader, `dictate` for dictation, and otherwise word or phrase exploration (`w`, `wlist`, `ngram`, `sl`, `ml`, `url`).

#### Scenario: Open a game
- **WHEN** `/words/?game=1&url=/game/verbs-1.txt` is opened
- **THEN** the irregular verbs voice game starts

### Requirement: Voice game format and flow

A game file SHALL be parsed as `:tag:` lines, with tasks separated by `::`. Each task speaks `:say:`, shows `:write:`, accepts any `:accept:` alternative, and speaks the `:error:` tip for a matching wrong answer. Tasks SHALL be shuffled unless `:norandom:` is present.

#### Scenario: Known wrong answer
- **WHEN** the answer matches an `:error:` entry
- **THEN** the tip for that error is spoken

#### Scenario: Fixed order
- **WHEN** a game file contains `:norandom:`
- **THEN** tasks are presented in file order

### Requirement: Embeddable game

`embed.html?game=1&url=<game>` SHALL run a voice game that works inside an iframe on another site, and `demo-embed.html` SHALL demonstrate the embed code.

#### Scenario: Embedded game
- **WHEN** `embed.html?game=1&url=/game/verbs-1.txt` is loaded in an iframe
- **THEN** the game runs inside the iframe
