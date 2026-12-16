#!/usr/bin/env bash
set -euo pipefail
root=$(cd "$(dirname "$0")" && pwd)
compiler=${CC:-/usr/bin/gcc}
source=$1
build=$2
pin=$3
lib=()
for name in semantic parser lexer checked syntax source diagnostic; do
    lib+=("$build/libnewlang_$name.a")
done
command=("$compiler" -std=c17 -Wall -Wextra -Werror -pedantic -O2 -I"$source/include" -I"$source/tests/support" -I"$source/src" "$root/probe.c" "${lib[@]}" -o "$root/$pin-probe")
printf '%q ' "${command[@]}" > "$root/$pin-probe.command"
printf '\n' >> "$root/$pin-probe.command"
"${command[@]}"
