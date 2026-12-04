# media-player Specification

## Purpose

Describes media playback on the Tasks page: YouTube and HTML audio/video (including live streams), fragment looping with repeats, multi-speed playback, pauses for repetition, and recording.

## Requirements

### Requirement: Supported media

The Tasks page SHALL play YouTube videos through the YouTube IFrame API, and direct audio/video URLs (including HLS `.m3u8` and radio streams) through HTML5 media elements.

#### Scenario: Live radio
- **WHEN** a station link in `/tasklist/live-radio.txt` is clicked
- **THEN** the stream plays in the HTML audio player

### Requirement: Fragment replay loop

The player SHALL replay a fragment (a cue or an `s`–`e` range) the set number of times. Successive repetitions SHALL step through the configured speed list (default `1, 0.7`), with a pause between repetitions scaled by the pause factor. A repeat count of `0` SHALL loop without end.

#### Scenario: Two repetitions at two speeds
- **WHEN** a cue is played with repeats 2 and speeds `1, 0.7`
- **THEN** the fragment plays at normal speed, pauses, and then plays at 0.7× speed

### Requirement: Pause extender for continuous media

For HTML audio/video, when pause extension is on, the page SHALL detect silence in the audio and extend the pause or replay the last phrase, stepping through the advanced speeds on each replay.

#### Scenario: Replay on pause
- **WHEN** pause extension is on and a silence is detected after a phrase
- **THEN** playback pauses for the extended duration and replays the phrase according to the settings

### Requirement: Recording and comparison

When recording is enabled, the page SHALL record the learner after a fragment and SHALL let them play the recording back.

#### Scenario: Record after fragment
- **WHEN** recording is on and a fragment finishes
- **THEN** the microphone records and the take can be played back

### Requirement: Playing cue is visibly marked

While a cue's fragment is playing, its cue button SHALL be marked with a fill in the Task page action color in addition to the pause glyph, in day and night mode. The mark SHALL be removed when playback of that cue stops or another cue starts. The mark SHALL not rely on motion; with reduced motion it SHALL appear without a transition.

#### Scenario: Cue playing
- **WHEN** the learner clicks a line's ▷ and the fragment plays
- **THEN** that cue button shows the pause glyph on the action-color fill

#### Scenario: Switch cue
- **WHEN** another cue is clicked while the first plays
- **THEN** only the new cue button is marked

#### Scenario: Stop
- **WHEN** playback is stopped with Escape
- **THEN** no cue button is marked
