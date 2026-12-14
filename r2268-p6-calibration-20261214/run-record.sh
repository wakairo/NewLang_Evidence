#!/usr/bin/env bash
set -eu
case_name=$1
stage=$2
shift 2
case "$case_name:$stage" in
  *[!a-zA-Z0-9_.:-]*) exit 99;;
esac
log="raw/$case_name/$stage"
mkdir -p "raw/$case_name"
test ! -e "$log.exit"
date -u +%FT%TZ > "$log.utc"
printf 'LC_ALL=C timeout 45s' > "$log.command"
printf ' %q' "$@" >> "$log.command"
printf '\n' >> "$log.command"
code=0
LC_ALL=C timeout 45s "$@" > "$log.stdout" 2> "$log.stderr" || code=$?
printf '%d\n' "$code" > "$log.exit"
printf '%s %s exit %d\n' "$case_name" "$stage" "$code"
cat "$log.stdout" "$log.stderr"
