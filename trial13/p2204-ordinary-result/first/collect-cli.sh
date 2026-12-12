#!/usr/bin/env bash
set -euo pipefail
compiler=$1
input_dir=$2
raw_root=$3
mkdir -p "$raw_root"
for source in "$input_dir"/*.nl; do
  name=$(basename "$source" .nl)
  raw=$raw_root/$name
  mkdir "$raw"
  sha256sum "$source" > "$raw/source.sha256"
  status=0
  "$compiler" --check "$source" > "$raw/check.stdout" 2> "$raw/check.stderr" || status=$?
  printf '%s\n' "$status" > "$raw/check.status"
  status=0
  "$compiler" "$source" > "$raw/c17.stdout" 2> "$raw/c17.stderr" || status=$?
  printf '%s\n' "$status" > "$raw/c17.status"
  printf 'P6 named output sentinel\n' > "$raw/named.c"
  status=0
  "$compiler" --emit-c17-to "$raw/named.c" "$source" > "$raw/named.stdout" 2> "$raw/named.stderr" || status=$?
  printf '%s\n' "$status" > "$raw/named.status"
  printf '%-23s CHECK=%s C17=%s named=%s ' "$name" "$(cat "$raw/check.status")" "$(cat "$raw/c17.status")" "$status"
  if test -s "$raw/check.stderr"; then head -n 1 "$raw/check.stderr"; else head -n 1 "$raw/c17.stderr"; fi
  if test "$status" -ne 0; then
    test "$(cat "$raw/named.c")" = 'P6 named output sentinel'
    test ! -s "$raw/c17.stdout"
  fi
done
