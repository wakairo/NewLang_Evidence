#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
compiler=$(realpath "$1")
out=$(mktemp -d)
trap 'rm -rf -- "$out"' EXIT
"$compiler" --emit-c17-to "$out/grow.c" inputs/sum.nl
gcc-14 -std=c17 -Wall -Wextra -Werror -pedantic -O2 "$out/grow.c" trace.c \
    -Wl,--wrap=calloc,--wrap=free -o "$out/grow"
for mode in 0 1 2; do
    PANK_GROW_FAIL="$mode" "$out/grow" >"$out/trace-$mode"
done
diff -u <(printf 'A1:4\nA2:8\nF1\nF2\n') "$out/trace-0"
diff -u <(printf 'N1:4\n') "$out/trace-1"
diff -u <(printf 'A1:4\nN2:8\nF1\n') "$out/trace-2"
for mode in 0 1 2; do
    printf '%s\t' "$mode"
    paste -sd ' ' "$out/trace-$mode"
done
