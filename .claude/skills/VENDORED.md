# Third-party skills (vendored)

These skills were copied into the repo on 2026-12-02 after their contents were read. Treat them as read-only: don't edit vendored files, and record project-specific rules in `CLAUDE.md` instead. To update a skill, re-copy it from a newer clone of its source and update this table.

| Skill | Source | Version / commit | License | Notes |
|---|---|---|---|---|
| `impeccable` | github.com/pbakaus/impeccable (`.claude/skills/impeccable`) | skill 4.13.0, engine 0.1.34, `b539465` | Apache-2.0 | Also `.claude/agents/impeccable-*.md`. Its hooks are not installed. The engine binary downloads to `~/.impeccable/bin` on first run (checksums pinned). Telemetry is off. |
| `ui-ux-pro-max` | github.com/nextlevelbuilder/ui-ux-pro-max-skill (copied from the owner's my-app install) | lock hash `27b1e8c9…` | see upstream | Python standard library only. Don't use `--persist`: `docs/DESIGN.md` is the design system. |
| `emil-design-eng` | github.com/emilkowalski/skills (`skills/emil-design-eng`) | `cdc447a` | MIT | Examples use React and Motion. Here, translate them to CSS transitions and WAAPI. |
| `review-animations` | github.com/emilkowalski/skills (`skills/review-animations`) | `cdc447a` | MIT | |
| `humanizer` | github.com/blader/humanizer (`SKILL.md` only) | 4.0.0, `a32f244` | MIT | |
| `git-commit` | github.com/github/awesome-copilot (`skills/git-commit`), copied from the owner's my-app install | lock hash `2607fc60…` | MIT | Project rules (scopes, body, no `git add -p`, no push) are in `CLAUDE.md` → Commits. |
| `webapp-testing` | github.com/anthropics/skills (`skills/webapp-testing`) | `6e83444` | see `LICENSE.txt` | Needs Python Playwright on the machine. It was installed on 2026-12-02 (`python3 -m pip install playwright`, 1.65.3, plus `python3 -m playwright install chromium`). It is not a project dependency: nothing is added to the repo. |

Figma skills (`figma:*`) come from the global Figma plugin and are not vendored here.
