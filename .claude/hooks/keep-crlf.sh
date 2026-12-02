#!/bin/bash
# PostToolUse hook (Edit|Write): keep CRLF line endings in files that use CRLF in HEAD.
# Most repo files are CRLF; agent edits/writes may introduce bare LF. LF files and new files are left alone.
# No dependencies: bash, git, perl (core JSON::PP).

proj="${CLAUDE_PROJECT_DIR:-$(pwd)}"
file=$(perl -MJSON::PP -e 'local $/; my $j = eval { decode_json(<STDIN>) } || {}; print(($j->{tool_input} || {})->{file_path} // "")')

[ -n "$file" ] && [ -f "$file" ] || exit 0
case "$file" in "$proj"/*) ;; *) exit 0 ;; esac

rel="${file#"$proj"/}"
git -C "$proj" cat-file -e "HEAD:$rel" 2>/dev/null || exit 0   # new file: leave as written

crlf_in_head=$(git -C "$proj" show "HEAD:$rel" | grep -c $'\r$')
[ "$crlf_in_head" -gt 0 ] || exit 0                               # LF file in HEAD: leave alone

perl -ne 'exit 1 if /(?<!\r)\n/' "$file" && exit 0               # no bare LF: nothing to do
perl -pi -e 's/\r?\n/\r\n/' "$file"
exit 0
