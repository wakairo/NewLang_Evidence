#!/usr/bin/env bash
set -euo pipefail
task=$PWD
record="$PWD/../../p2134-next-caller/run-recorded.sh"
cmake="$PWD/../../p1863-repair-af098e9f/tools/cmake/data/bin/cmake"
scratch=$(mktemp -d /dev/shm/p2137-p584-baseline.XXXXXX)
trap 'rm -rf -- "$scratch"' EXIT
mkdir "$scratch/temp"
export TMPDIR="$scratch/temp"
for pin in c9f1642294b6e8f766845f635a838dc7cc46a938 ca746cda3b203de573dfd945e6d57eb39068e408; do
    part="$scratch/${pin:0:8}"
    logs="$task/raw/p584-${pin:0:8}"
    mkdir -p "$logs" "$part/source"
    git -C source archive "$pin" CMakeLists.txt cmake include src tests | tar -x -C "$part/source"
    bash "$record" "$logs/configure" "$cmake" -S "$part/source" -B "$part/build" -DNEWLANG_FRONTEND_ONLY=ON -DBUILD_TESTING=OFF -DCMAKE_BUILD_TYPE=Release -DCMAKE_C_COMPILER=/usr/bin/gcc
    bash "$record" "$logs/build" "$cmake" --build "$part/build" --parallel 4 --target newlangc
    for source in "$part/source/tests/p584/backend_unsupported.nl" "$task/source/tests/p584/conditional_call_unsupported.nl"; do
        name=${source##*/}
        bash "$record" "$logs/$name-check" "$part/build/newlangc" --check "$source"
        status=0
        bash "$record" "$logs/$name-c17" "$part/build/newlangc" "$source" || status=$?
        if [[ "$pin" == ca746cda* && "$name" == backend_unsupported.nl ]]; then
            test "$status" = 0 && test -s "$logs/$name-c17.stdout"
        else
            test "$status" = 4 && test ! -s "$logs/$name-c17.stdout"
            rg -q 'V1-BACKEND-UNSUPPORTED' "$logs/$name-c17.stderr"
        fi
    done
    (cd "$logs" && sha256sum -- *) > "$logs.sha256"
    rm -rf -- "$part"
done
