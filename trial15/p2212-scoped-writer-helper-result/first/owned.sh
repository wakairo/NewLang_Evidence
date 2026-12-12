#!/usr/bin/env bash
set -euo pipefail
cc -std=c17 -pedantic-errors -Wall -Wextra -Werror -Isource/include \
  source/tests/p2212/probe.c -o first/owned-probe \
  -Lfirst/libs -lnewlang_semantic -lnewlang_parser -lnewlang_diagnostic \
  -lnewlang_checked -lnewlang_syntax -lnewlang_lexer -lnewlang_source
status=0
for source in first/inputs/helper-{bound-0,bound-1,direct-0,direct-1,argument-0}.nl; do
  folder="first/raw/$(basename "${source%.nl}")"
  printf '%q %q\n' first/owned-probe "$source" > "$folder/owned.command"
  run=0
  first/owned-probe "$source" > "$folder/owned.stdout" 2> "$folder/owned.stderr" || run=$?
  printf '%s\n' "$run" > "$folder/owned.status"
  printf '%s owned=%s ' "$source" "$run"
  cat "$folder/owned.stdout" "$folder/owned.stderr"
  if (( run )); then status=$run; fi
done
exit "$status"
