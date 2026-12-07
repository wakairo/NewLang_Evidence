#!/usr/bin/env bash
set -euo pipefail
compiler=$(realpath "$1")
owned=$(realpath "$2")
logs="$3"
record=$(realpath ../p2134-next-caller/run-recorded.sh)
mkdir "$logs"
scratch=$(mktemp -d /tmp/p2150-mixed-observe.XXXXXX)
trap 'rm -rf -- "$scratch"' EXIT
sdk=$(realpath ../repo/.deps/toolchains/debian-13-x86_64-7c9921be7919a10d/newlang-llvm-23.1.3-linux-x64/bin)
bash "$record" "$logs/compiler" sha256sum "$compiler"
(cd repair/first && sha256sum -c SHA256SUMS)
for source in repair/first/*.nl; do
    name=${source##*/}
    key="$logs/${name%.nl}"
    target="$scratch/existing.c"
    absent="$scratch/absent.c"
    rm -f -- "$absent"
    printf 'retain this existing output\n' > "$target"
    cp -p "$target" "$scratch/sentinel"
    stat -c '%i %y %z %s' "$target" > "$key.before"
    check=0; emit=0; named=0; missing=0
    bash "$record" "$key.check" "$compiler" --check "$source" || check=$?
    bash "$record" "$key.emit" "$compiler" "$source" || emit=$?
    bash "$record" "$key.named" "$compiler" --emit-c17-to "$target" "$source" || named=$?
    test "$emit" == "$named"
    test ! -s "$key.named.stdout"
    if [[ $named == 0 ]]; then
        cmp "$key.emit.stdout" "$target"
        cp "$target" "$key.named-output.c"
        for host in /usr/bin/gcc "$sdk/clang"; do
            for opt in 0 2; do
                at="$key-${host##*/}-O$opt"
                bash "$record" "$at.compile" "$host" -x c -std=c17 -Wall -Wextra -Werror \
                    -pedantic-errors "-O$opt" "$target" -o "$scratch/program"
                bash "$record" "$at.native" "$scratch/program"
            done
        done
    else
        test ! -s "$key.emit.stdout"
        cmp "$target" "$scratch/sentinel"
        stat -c '%i %y %z %s' "$target" > "$key.after"
        cmp "$key.before" "$key.after"
        bash "$record" "$key.absent" "$compiler" --emit-c17-to "$absent" "$source" || missing=$?
        test "$missing" == "$named"
        test ! -s "$key.absent.stdout"
        test ! -e "$absent"
    fi
    if [[ $check == 0 ]]; then
        bash "$record" "$key.owned" "$owned" "$source" || true
    fi
    printf '%s CHECK/C17/named=%s/%s/%s stdout-bytes=%s\n' \
        "$name" "$check" "$emit" "$named" "$(wc -c < "$key.emit.stdout")"
done | tee "$logs/summary.txt"
