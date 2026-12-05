#!/usr/bin/env bash
set -uo pipefail
label=$1
shift
printf '%q ' "$@" > "$label.command"
printf '\n' >> "$label.command"
date -u +%Y-%m-%dT%H:%M:%SZ > "$label.started"
status=0
"$@" > "$label.stdout" 2> "$label.stderr" || status=$?
date -u +%Y-%m-%dT%H:%M:%SZ > "$label.finished"
printf '%s\n' "$status" > "$label.status"
if test "$status" -ne 0; then tail -30 "$label.stderr" >&2; fi
exit "$status"
