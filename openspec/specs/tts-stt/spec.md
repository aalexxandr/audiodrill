# tts-stt Specification

## Purpose

Describes speech features based on the Web Speech API: text-to-speech (TTS) for words, sentences and whole texts (reader and shadowing), and speech-to-text (STT) for dictation and voice answers.

## Requirements

### Requirement: Text-to-speech playback

The site SHALL speak text with the browser's speech synthesis in the task language, and SHALL let the user pick a voice. The picked voice SHALL be remembered in `localStorage.pickedVoices`. If the language has no voice, the site SHALL show a message saying so.

#### Scenario: No voice for language
- **WHEN** TTS is requested for a language that has no installed voice
- **THEN** a message reports that there is no voice for that language

### Requirement: Sentence reader and shadowing

On the Tasks page, the TTS reader SHALL split the text into sentences and read them one at a time. In shadowing mode it SHALL leave a pause after each sentence for the learner to repeat it.

#### Scenario: Shadow a text
- **WHEN** the learner starts shadowing on a task text
- **THEN** each sentence is spoken and followed by a pause long enough to repeat it

### Requirement: Click to hear

When `TTSOnClick` is on, clicking a word in the task text SHALL speak it. When `useDictionaryAudio` is on, the page SHALL first try a dictionary recording.

#### Scenario: Click a word
- **WHEN** TTS-on-click is on and the learner clicks a word
- **THEN** the word is spoken

### Requirement: Speech recognition

Where the browser supports speech recognition, the site SHALL accept spoken input for dictation and voice answers in the task language. It SHALL show the microphone state, and SHALL report when the microphone is turned off.

#### Scenario: Unsupported browser
- **WHEN** speech recognition is not available
- **THEN** the voice-input features are unavailable and the rest of the page still works
