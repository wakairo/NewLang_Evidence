#!/usr/bin/env bash
set -euo pipefail
compiler="$(realpath "$1")"
inputs="$(realpath "$2")"
raw="$(realpath "$3")"
record() {
  local result="$1" rc=0
  shift
  printf '%q ' "$@" > "$result.command"
  printf '\n' >> "$result.command"
  "$@" > "$result.stdout" 2> "$result.stderr" || rc=$?
  printf '%s\n' "$rc" > "$result.status"
}
for source in "$inputs"/*.nl; do
  name="$(basename "$source" .nl)"
  item="$raw/$name"
  mkdir "$item"
  printf '%s\n' 'P6 declares a sentinel to check the existing destination' > "$item/sentinel"
  cp "$item/sentinel" "$item/existing.c"
  record "$item/check" "$compiler" --check "$source"
  record "$item/stdout-c17" "$compiler" "$source"
  record "$item/existing" "$compiler" --emit-c17-to "$item/existing.c" "$source"
  record "$item/absent" "$compiler" --emit-c17-to "$item/absent.c" "$source"
  if cmp -s "$item/sentinel" "$item/existing.c"; then existing=preserved; else existing=changed; fi
  if test -e "$item/absent.c"; then absent=created; else absent=absent; fi
  printf '%s %s %s %s stdout=%s existing=%s absent=%s\n' "$name" \
    "$(cat "$item/check.status")" "$(cat "$item/stdout-c17.status")" "$(cat "$item/existing.status")" \
    "$(wc -c < "$item/stdout-c17.stdout")" "$existing" "$absent"
  if test -s "$item/check.stderr"; then cat "$item/check.stderr";
  elif test -s "$item/stdout-c17.stderr"; then cat "$item/stdout-c17.stderr"; fi
done
