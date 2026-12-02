# Tasks

## 1. Short URL failure (B1)

- [ ] 1.1 In `index.html`, change `response.status` to `res.status` in the `expandUrl` error branch, and check that the caller falls through to the landing page when expansion returns `''`. Verify: open `/index.html?shorturl=__invalid__` with the network response forced to fail (or with the browser offline after load), and check that the console logs the status, that no ReferenceError appears, and that the landing page shows.

## 2. ioRequest method (B2)

- [ ] 2.1 List all `ioRequest(` callers that pass a method other than GET, and record what each one expects. Verify by listing them in this task.
- [ ] 2.2 In `parts/audiodrill-task.js`, change `const options = { method2 };` to `const options = { method: method2 };`. Verify in DevTools → Network that a non-GET caller from 2.1 now sends the right method, and that GET callers (task loading) still work on `task.html` and `words/`.

## 3. Implicit globals and mojibake (B3-B5)

- [ ] 3.1 Declare `key` in the `index.html` redirect loop (`for (const key of …)`). Verify that `/?w=test` still goes to `/words/?w=test`.
- [ ] 3.2 For each implicit global in `parts/vocab.js`, `embed.html` and `words/index.html`, check with grep whether other scripts use it. Then declare it locally (`const`/`let`), or keep it shared and declare it with top-level `var`. Verify that the vocab panel on `task.html`, the voice game on `embed.html` and the `words/` page work.
- [ ] 3.3 Fix the `ðŸ˜Š` mojibake in `embed.html`. Verify with `grep -n "ðŸ" embed.html`, which should return nothing.
- [ ] 3.4 Remove B1-B5 from `docs/KNOWN_ISSUES.md` and the matching rows from the "Don't copy these" table in `docs/CODE_STYLE.md` that cite those lines. Verify that no doc still cites the fixed line numbers.

## 4. Integration check

- [ ] 4.1 Run the style-reviewer agent on the diff. Verify that it reports no blocking findings and that every modified file keeps its original line endings.
- [ ] 4.2 QA loop: run the qa-tester agent on every page that loads `parts/audiodrill-task.js` (`task.html`, `words/`, `embed.html`, `info/`, `demo-embed.html`) plus the B1 short-URL scenario. Fix any bugs it reports and re-run it until it returns PASS. Verify with `.claude/hooks/qa-gate.sh status`, which should report PASS.
