# Tasks

## 1. Confirm

- [ ] 1.1 For every candidate file, `grep -rF "<basename>"` across the repo (excluding `.git`, `docs/` and `openspec/`) and confirm there are no references. Verify by recording the grep results in this change.
- [ ] 1.2 Ask the owner whether `/embed-demo` and `/go/tv` are linked from outside (site links, docs, Netlify analytics). Verify by recording the answer here.

## 2. Remove

- [ ] 2.1 `git rm` the three `test/test show transl - Copy*.html` files and the three `tasklist/* - Copy*.txt` files. Verify with `git status`, which shows only these deletions.
- [ ] 2.2 `git rm unused-task.txt game/games.zip`. Verify that `grep -r "AIzaSy" .` finds nothing outside `.git`.
- [ ] 2.3 Depending on the answer to 1.2, `git rm embed-demo.html` and/or `go/tv.html`. Verify by noting the decision in `docs/KNOWN_ISSUES.md`.
- [ ] 2.4 Update `docs/KNOWN_ISSUES.md` and `docs/ARCHITECTURE.md` to drop the removed files. Verify that `grep -n "Copy\|unused-task\|games.zip" docs/*.md` shows no stale mentions.

## 3. Check

- [ ] 3.1 Run the style-reviewer agent on the diff. Verify that it reports no blocking findings.
- [ ] 3.2 QA loop: run the qa-tester agent on `/index.html?home`, `/task.html?t=/tasklist/default.txt`, `/task.html?t=/tasklist/live-tv.txt` and `/demo-embed.html`. Fix any bugs it reports and re-run it until it returns PASS. Verify with `.claude/hooks/qa-gate.sh status`, which should report PASS.
