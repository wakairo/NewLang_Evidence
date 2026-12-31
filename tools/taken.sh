#!/bin/bash
set -euo pipefail
build=$(cd -- "${1:?Build root}" && pwd)
ev=$(cd -- "$(dirname "$0")/.." && pwd)
out=${2:?New output directory}
clang=${CLANG:?Clang with strict warning support}
mkdir "$out"
input="$ev/inputs/taken-conditional-trial.pank"
printf 'version\tcheck\temit\tplain_clang\tclang_asan\trelease_mentions\n'
for side in base head; do
    bin="$build/build-$side/newlangc"
    "$bin" --check "$input" >"$out/$side.check.stdout" 2>"$out/$side.check.stderr"
    "$bin" --emit-c17-to "$out/$side.c" "$input" >"$out/$side.emit.stdout" 2>"$out/$side.emit.stderr"
    flags=(-std=c17 -Wall -Wextra -Wpedantic -Werror -O2)
    "$clang" "${flags[@]}" -c "$out/$side.c" -o "$out/$side.o" >"$out/$side.clang.stdout" 2>"$out/$side.clang.stderr" && plain=0 || plain=$?
    "$clang" "${flags[@]}" -fsanitize=address -fno-sanitize-recover=all -c "$out/$side.c" -o "$out/$side.asan.o" >"$out/$side.asan.stdout" 2>"$out/$side.asan.stderr" && san=0 || san=$?
    mentions=$(rg -c -F nl_release_one "$out/$side.c")
    if test "$side" = base; then
        test "$plain" = 0 && test "$san" = 0 && test "$mentions" = 2
    else
        test "$plain" = 1 && test "$san" = 1 && test "$mentions" = 1
        rg -F "unused variable 'nl_release_one' [-Werror,-Wunused-variable]" "$out/$side.clang.stderr" >/dev/null
        rg -F "unused variable 'nl_release_one' [-Werror,-Wunused-variable]" "$out/$side.asan.stderr" >/dev/null
    fi
    printf '%s\t0\t0\t%s\t%s\t%s\n' "$side" "$plain" "$san" "$mentions"
done
