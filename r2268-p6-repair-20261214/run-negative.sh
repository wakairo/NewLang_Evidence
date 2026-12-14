#!/usr/bin/env bash
set -eu
case_name=$1
input="inputs/$case_name.pank"
output="raw/$case_name/should-not-exist.c"
test ! -e "$output" && test ! -L "$output"
./run-record.sh "$case_name" check build/newlangc --check "$input"
check_status=$(cat "raw/$case_name/check.exit")
if [ "$check_status" -ne 3 ]; then
  printf '%s\n' 'Stop after unexpected CHECK status; named emission was not invoked.'
  exit 1
fi
./run-record.sh "$case_name" emit build/newlangc --emit-c17-to "$output" "$input"
emit_status=$(cat "raw/$case_name/emit.exit")
if [ "$emit_status" -ne 3 ] || [ -e "$output" ] || [ -L "$output" ] || [ -s "raw/$case_name/emit.stdout" ]; then
  printf '%s\n' 'Stop after unexpected named-emission status or output.'
  exit 2
fi
printf '%s\n' 'Named C17 output path absent; CHECK and named emission exit 3.' > "raw/$case_name/no-output"
cat "raw/$case_name/no-output"
