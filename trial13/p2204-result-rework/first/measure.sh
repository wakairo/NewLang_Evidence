#!/usr/bin/env bash
set -euo pipefail
compiler="$(realpath "$1")"
inputs="$(realpath "$2")"
raw="$(realpath "$3")"
run() {
  local name="$1" rc=0
  shift
  printf '%q ' "$@" > "$name.command"
  printf '\n' >> "$name.command"
  "$@" > "$name.stdout" 2> "$name.stderr" || rc=$?
  printf '%s\n' "$rc" > "$name.status"
}
for src in "$inputs"/*.nl; do
  name="$(basename "$src" .nl)"
  item="$raw/$name"
  mkdir -p "$item"
  printf '%s\n' 'P6 original destination' > "$item/expected"
  cp "$item/expected" "$item/named.c"
  run "$item/check" "$compiler" --check "$src"
  run "$item/c17" "$compiler" "$src"
  run "$item/named" "$compiler" --emit-c17-to "$item/named.c" "$src"
  { cmp -s "$item/expected" "$item/named.c" && echo same; } > "$item/destination" || echo changed > "$item/destination"
  printf '%s\tCHECK=%s C17=%s named=%s C17bytes=%s dest=%s\n' "$name" \
    "$(cat "$item/check.status")" "$(cat "$item/c17.status")" "$(cat "$item/named.status")" \
    "$(wc -c < "$item/c17.stdout")" "$(cat "$item/destination")"
  if test -s "$item/check.stderr"; then cat "$item/check.stderr";
  elif test -s "$item/c17.stderr"; then cat "$item/c17.stderr"; fi
done
