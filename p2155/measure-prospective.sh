#!/usr/bin/env bash
set -euo pipefail
build=$(realpath "$1")
logs=$2
record=$(realpath ../p2134-next-caller/run-recorded.sh)
mkdir "$logs"
scratch=$(mktemp -d /tmp/p2155-output.XXXXXX)
trap 'rm -rf -- "$scratch"' EXIT
(cd "${P2155_CASES:-first}" && sha256sum -c SHA256SUMS)
bash "$record" "$logs/compiler" sha256sum "$build/newlangc"
bash "$record" "$logs/phase-build" /usr/bin/gcc -std=c17 -Wall -Wextra -Werror -pedantic-errors \
    -I source/include phase.c -Wl,--start-group "$build"/libnewlang_*.a \
    -Wl,--end-group -o "$scratch/phase"
for specimen in "${P2155_CASES:-first}"/*.nl; do
    name=${specimen##*/}
    key="$logs/${name%.nl}"
    target="$scratch/existing.c"
    absent="$scratch/absent.c"
    rm -f -- "$absent"
    printf 'retain this existing output\n' > "$target"
    cp -p "$target" "$scratch/sentinel"
    stat -c '%i %y %z %s' "$target" > "$key.before"
    bash "$record" "$key.phase" "$scratch/phase" "$specimen"
    check=0; emit=0; named=0; missing=0
    bash "$record" "$key.check" "$build/newlangc" --check "$specimen" || check=$?
    bash "$record" "$key.emit" "$build/newlangc" "$specimen" || emit=$?
    bash "$record" "$key.named" "$build/newlangc" --emit-c17-to "$target" "$specimen" || named=$?
    test "$emit" == "$named"
    test ! -s "$key.named.stdout"
    if [[ $named == 0 ]]; then
        cmp "$key.emit.stdout" "$target"
        cp "$target" "$key.named-output.c"
        bash "$record" "$key.strict" /usr/bin/gcc -std=c17 -Wall -Wextra -Werror \
            -pedantic-errors -O2 "$target" -o "$scratch/native"
        bash "$record" "$key.native" "$scratch/native"
    else
        test ! -s "$key.emit.stdout"
        cmp "$target" "$scratch/sentinel"
        stat -c '%i %y %z %s' "$target" > "$key.after"
        cmp "$key.before" "$key.after"
        bash "$record" "$key.absent" "$build/newlangc" --emit-c17-to "$absent" "$specimen" || missing=$?
        test "$missing" == "$named"
        test ! -s "$key.absent.stdout"
        test ! -e "$absent"
    fi
    phase=$(awk '/^(SOURCE|REGISTRATION|ACTUAL|OWNED) / { printf "%s %s %s; ", $1,$2,$3 }' "$key.phase.stdout")
    printf '%s %sCLI=%s/%s/%s stdout-bytes=%s\n' \
        "$name" "$phase" "$check" "$emit" "$named" "$(wc -c < "$key.emit.stdout")"
done | tee "$logs/summary.txt"
