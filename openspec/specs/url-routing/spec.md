# url-routing Specification

## Purpose

Describes how addresses on audiodrill.com reach the right page: the landing page redirector (`index.html`), the client-side 404 router (`404.html`) and Netlify short links (`_redirects`). Baseline recorded at the 2026-12 handover.

## Requirements

### Requirement: Landing page redirects returning visitors and parameterised links

`index.html` SHALL run its routing before rendering. With `?home` it SHALL stay on the landing page. With any of the keys `wlist`, `w`, `sl`, `ml`, `game`, `shadow-read`, `tts-read`, `dictate`, `ngram` it SHALL go to `/words/` with the same query string. Otherwise, if there is any query string or `localStorage` is not empty, it SHALL go to `/task.html` with the same query string.

#### Scenario: First visit
- **WHEN** a visitor with empty localStorage opens `/`
- **THEN** the landing page is shown

#### Scenario: Returning visitor
- **WHEN** a visitor whose localStorage holds any key opens `/`
- **THEN** the browser goes to `/task.html`

#### Scenario: Forced landing page
- **WHEN** `/?home` is opened with localStorage set
- **THEN** the landing page is shown

#### Scenario: Words keys
- **WHEN** `/?w=example` is opened
- **THEN** the browser goes to `/words/?w=example`

### Requirement: Short URL expansion

`index.html` SHALL expand `?shorturl=<code>` through the Google Apps Script endpoint and go to the returned address.

#### Scenario: Short URL
- **WHEN** `/?shorturl=abc` is opened and the script returns a long URL
- **THEN** the browser goes to that URL

### Requirement: Pretty paths via the 404 router

For unknown paths, `404.html` SHALL route `/t/<path>`, `/l/<path>`, `/m/<path>` and `/txt/<path>` to `/task.html?<type>=<path>` and keep any query keys. A `t` path without `//` SHALL get a leading `/`, and `s2//` SHALL be restored to `s2://`. A path that is a pasted Google Docs document URL SHALL open as `task.html?t=<url>`, and a pasted YouTube URL as `task.html?m=<url>`. `/t`, `/m` and `/txt` SHALL open `/task.html`, and `/w` SHALL open `/words/`.

#### Scenario: Task by pretty path
- **WHEN** `/t/tasklist/live-tv.txt` is opened
- **THEN** the browser goes to `/task.html?t=/tasklist/live-tv.txt`

#### Scenario: Pasted YouTube link
- **WHEN** `/https://youtu.be/<id>` is opened
- **THEN** the browser goes to `/task.html?m=https://youtu.be/<id>`

### Requirement: Netlify short links

`_redirects` SHALL map short links to tasks, info pages and external resources, e.g. `/tv` → `/?t=/tasklist/live-tv.txt`, `/radio` → `/?t=/tasklist/live-radio.txt`, `/w/:slug` → `/words/?w=:slug`, `/g/*` → `/words/?game=1&url=//:splat`, `/u/*` → `/?u=:splat`.

#### Scenario: Live TV short link
- **WHEN** `/tv` is requested
- **THEN** Netlify redirects to `/?t=/tasklist/live-tv.txt`, which then opens the Tasks page
