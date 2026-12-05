#!/usr/bin/env bash
set -euo pipefail
home_dir=$PWD
record="$PWD/../p2134-next-caller/run-recorded.sh"
cmake="$PWD/../p1863-repair-af098e9f/tools/cmake/data/bin/cmake"
scratch=$(mktemp -d /dev/shm/p2137-gate0.XXXXXX)
trap 'rm -rf -- "$scratch"' EXIT
mkdir "$scratch/temp"
export TMPDIR="$scratch/temp"
for pin in 79ead9e7b9a067cf6ecc56e982231b39e1ccbc3f c9f1642294b6e8f766845f635a838dc7cc46a938; do
    part="$scratch/${pin:0:8}"
    logs="$home_dir/raw/gate0-correct-${pin:0:8}"
    mkdir -p "$part/source" "$logs"
    git -C ../repo archive "$pin" CMakeLists.txt cmake include src tests | tar -x -C "$part/source"
    bash "$record" "$logs/configure" "$cmake" -S "$part/source" -B "$part/build" -DNEWLANG_FRONTEND_ONLY=ON -DBUILD_TESTING=OFF -DCMAKE_BUILD_TYPE=Release -DCMAKE_C_COMPILER=/usr/bin/gcc
    bash "$record" "$logs/build" "$cmake" --build "$part/build" --parallel 5 --target newlangc
    cc="$part/build/newlangc"
    sha256sum "$cc" > "$logs/frontend.sha256"
    for source in "$home_dir"/controls/first/*.nl; do
        case_name=${source##*/}
        bash "$record" "$logs/$case_name-check" "$cc" --check "$source" || true
        bash "$record" "$logs/$case_name-c17" "$cc" "$source" || true
        saved="$part/out.preserved.c"
        printf 'original\n' > "$saved"
        bash "$record" "$logs/$case_name-named" "$cc" --emit-c17-to "$saved" "$source" || true
        cp "$saved" "$logs/$case_name-named.output"
    done
    (cd "$logs" && sha256sum -- *) > "$logs.sha256"
    rm -rf -- "$part"
done
