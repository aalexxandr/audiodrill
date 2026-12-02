# Proposal

## Why

The repo contains copies and parked files left over from years of development by one person: `- Copy` duplicates, a scratch file of unused code that includes a committed (public) Google API key, and an old archive. They confuse agents and new developers, who may edit or copy the wrong file, and they trip secret scanners. Git history keeps everything, so removing them loses nothing.

## What Changes

- Delete the unreferenced duplicates `test/test show transl - Copy.html`, `test/test show transl - Copy (2).html` and `test/test show transl - Copy (3).html`.
- Delete the stale task-list copies `tasklist/default - Copy.txt`, `tasklist/default - Copy (2).txt` and `tasklist/live-tv - Copy.txt`.
- Delete `unused-task.txt`, which holds parked code and the public YouTube InnerTube key.
- Delete `game/games.zip`, a 2020 archive whose files already exist unpacked.
- Delete `embed-demo.html` (an old demo, superseded by `demo-embed.html`), **only after** confirming that no external link uses `/embed-demo`.
- Decide about `go/tv.html`, which duplicates the `/tv` rule in `_redirects`. Keep it if `/go/tv` is linked from outside; otherwise delete it.
- Update `docs/KNOWN_ISSUES.md` (the dead-file table and the API-key risk) and `docs/ARCHITECTURE.md` (the `go/tv.html` and `embed-demo.html` rows).

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. No user-visible behavior changes, so `skip_specs: true` is set.

## Impact

- Only files are deleted. No code in `parts/*.js` or `parts/shared.css` is touched, and no page's behavior changes.
- No new dependency or CDN.
- Risk: some files in this repo can be loaded by URL from external content (drmedia.netlify.app, other sites), and grepping the repo cannot detect that. Mitigation: delete only files that are clearly copies or archives, and ask the owner before deleting `embed-demo.html` and `go/tv.html`.

## Out of scope

- `game/cloze1e.txt` and `game/sounds-*.txt`: they are not referenced in the repo but may be loaded from outside, so they stay.
- `changes.txt` (kept as history), `task-notes.md`, and the `test/` pages that are not copies.
- Removing dead *code* inside live files, such as the word-list code in `task.html` or the empty module block. That needs a separate change.
