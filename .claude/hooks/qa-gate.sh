#!/bin/bash
# QA gate: an agent may not finish a turn after changing site files until the qa-tester agent
# has passed the exact current state of those files. No dependencies: bash, git, shasum.
#
#   qa-gate.sh touched          PostToolUse(Edit|Write): mark the session dirty if a site file was edited
#   qa-gate.sh check            Stop hook: block (exit 2) while dirty site changes lack a matching QA pass
#   qa-gate.sh mark             qa-tester only, after a PASS: record the current state as tested
#   qa-gate.sh escalate "why"   hand an unresolved bug or a needed decision to the user: allow stopping
#   qa-gate.sh status           print the gate state
#
# "Site files" = everything except docs/, openspec/, .claude/, .impeccable/, *.md and repo config.
# State lives in .git/ (never committed).

proj="${CLAUDE_PROJECT_DIR:-$(git rev-parse --show-toplevel 2>/dev/null)}"
cd "$proj" 2>/dev/null || exit 0
gitdir=$(git rev-parse --absolute-git-dir 2>/dev/null) || exit 0
dirty_f="$gitdir/claude-qa-dirty"
pass_f="$gitdir/claude-qa-pass"
esc_f="$gitdir/claude-qa-escalated"

spec=(. ':(exclude)docs' ':(exclude)openspec' ':(exclude).claude' ':(exclude).impeccable'
      ':(exclude)*.md' ':(exclude).editorconfig' ':(exclude).gitignore')

is_site_path() { # $1: repo-relative path
  case "$1" in
    docs/*|openspec/*|.claude/*|.impeccable/*|.git/*|*.md|.editorconfig|.gitignore) return 1 ;;
  esac
  return 0
}

has_changes() {
  ! git diff HEAD --quiet -- "${spec[@]}" 2>/dev/null \
    || [ -n "$(git ls-files --others --exclude-standard -- "${spec[@]}")" ]
}

state_hash() {
  {
    git diff HEAD --binary -- "${spec[@]}"
    git ls-files --others --exclude-standard -z -- "${spec[@]}" |
      while IFS= read -r -d '' f; do printf '%s ' "$f"; shasum -a 256 < "$f"; done
  } | shasum -a 256 | cut -d' ' -f1
}

case "${1:-}" in
  touched)
    file=$(perl -MJSON::PP -e 'local $/; my $j = eval { decode_json(<STDIN>) } || {}; print(($j->{tool_input} || {})->{file_path} // "")')
    case "$file" in "$proj"/*) ;; *) exit 0 ;; esac
    is_site_path "${file#"$proj"/}" && touch "$dirty_f"
    exit 0
    ;;
  check)
    [ -f "$dirty_f" ] || exit 0
    if ! has_changes; then rm -f "$dirty_f"; exit 0; fi       # committed or reverted
    h=$(state_hash)
    [ "$(cat "$pass_f" 2>/dev/null)" = "$h" ] && exit 0
    [ "$(head -1 "$esc_f" 2>/dev/null)" = "$h" ] && exit 0
    cat >&2 <<'MSG'
QA gate: site files were changed and this exact state has no passing browser test yet.
Run the qa-tester agent on the change. If it reports bugs, fix them (only what the bugs require),
then run qa-tester again. Repeat until it reports PASS. The task is not done before that.
Only if a bug cannot be fixed without the user (needs a decision, out of scope, still failing after
3 fix attempts), run: .claude/hooks/qa-gate.sh escalate "<reason>" and explain it to the user.
MSG
    exit 2
    ;;
  mark)
    has_changes || { echo "qa-gate: no site changes to mark"; exit 0; }
    state_hash > "$pass_f"
    rm -f "$esc_f"
    echo "qa-gate: PASS recorded for the current state ($(cut -c1-12 "$pass_f"))"
    ;;
  escalate)
    [ -n "${2:-}" ] || { echo 'usage: qa-gate.sh escalate "<reason>"' >&2; exit 1; }
    { state_hash; printf '%s\n' "$2"; } > "$esc_f"
    echo "qa-gate: escalated to the user: $2"
    ;;
  status)
    if [ ! -f "$dirty_f" ]; then echo "clean: no agent edits to site files pending QA"
    elif ! has_changes; then echo "clean: no uncommitted site changes"
    else
      h=$(state_hash)
      if [ "$(cat "$pass_f" 2>/dev/null)" = "$h" ]; then echo "PASS recorded for the current state"
      elif [ "$(head -1 "$esc_f" 2>/dev/null)" = "$h" ]; then echo "ESCALATED: $(sed -n 2p "$esc_f")"
      else echo "PENDING: site changes need a qa-tester PASS"; fi
    fi
    ;;
  *) echo 'usage: qa-gate.sh touched|check|mark|escalate "<reason>"|status' >&2; exit 1 ;;
esac
exit 0
