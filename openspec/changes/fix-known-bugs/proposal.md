# Proposal

## Why

The handover review found small defects in production code (`docs/KNOWN_ISSUES.md`, B1-B5). One of them makes short-link failures fail silently, and another makes every non-GET request quietly send GET. They are cheap to fix, and fixing them before feature work starts means new code builds on helpers that work correctly.

## What Changes

- **B1** `index.html`: the short-URL lookup logs `response.status`, but its variable is `res`. When the lookup fails, a ReferenceError is thrown instead. Log `res.status`, and when expansion fails, show the landing page instead of breaking.
- **B2** `parts/audiodrill-task.js` `ioRequest`: `{ method2 }` must become `{ method: method2 }`, so that POST and other methods are actually sent.
- **B3/B4** Declare the implicit globals: `for (const key of …)` in `index.html`, and `parts`/`v`/`color`/`docTitles` in `parts/vocab.js`, `embed.html` and `words/index.html`. Check each one first: a name that is deliberately shared across scripts must stay global and must be declared with `var` at top level instead.
- **B5** `embed.html`: replace the mojibake `ðŸ˜Š` with `😊` in the commented-out line.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `url-routing`: the "Short URL expansion" requirement gains the failure behavior: if the lookup fails, the landing page is shown.

## Impact

- `parts/audiodrill-task.js` is shared. It is loaded by `task.html`, `words/index.html`, `embed.html`, `info/index.html` and `demo-embed.html`. The `ioRequest` fix changes the request method only for callers that pass a non-GET method. Find those callers first with `grep -n "ioRequest(" -r .` and check that their endpoints expect that method.
- `parts/vocab.js` is loaded by `task.html` and `words/index.html`.
- No new dependency or CDN. Minimal diffs, with CRLF line endings preserved.

## Out of scope

- Refactoring the duplicated callbacks in `task.html` and `words/index.html`.
- Converting the remaining `==` comparisons, retabbing, or other style cleanup.
- Reviewing the Firebase security rules, which is done in the Firebase console and is not a code change.
