#!/usr/bin/env bash
set -euo pipefail
task_dir=$PWD
record="$PWD/../p2134-next-caller/run-recorded.sh"
cmake="$PWD/../p1863-repair-af098e9f/tools/cmake/data/bin/cmake"
scratch=$(mktemp -d /dev/shm/p2137-prototype.XXXXXX)
trap 'rm -rf -- "$scratch"' EXIT
phase=$1
logs="$task_dir/raw/$phase"
mkdir "$logs" "$scratch/source" "$scratch/temp"
export TMPDIR="$scratch/temp"
git -C source archive HEAD CMakeLists.txt cmake include src tests | tar -x -C "$scratch/source"
cp source/src/{main.c,pure_u8_internal.h,c17_copy_call_internal.h} "$scratch/source/src/"
sed -i 's/return false;/return (fprintf(stderr, "%s:%d\\n", __func__, __LINE__), false);/' "$scratch/source/src/c17_copy_call_internal.h"
sha256sum "$scratch/source/src/"{main.c,pure_u8_internal.h,c17_copy_call_internal.h} > "$logs/source.sha256"
bash "$record" "$logs/configure" "$cmake" -S "$scratch/source" -B "$scratch/build" -DNEWLANG_FRONTEND_ONLY=ON -DBUILD_TESTING=OFF -DCMAKE_BUILD_TYPE=Release -DCMAKE_C_COMPILER=/usr/bin/gcc
bash "$record" "$logs/build" "$cmake" --build "$scratch/build" --parallel 5 --target newlangc
cc="$scratch/build/newlangc"
sha256sum "$cc" > "$logs/frontend.sha256"
for source in "$task_dir"/controls/first/*.nl; do
    case_name=${source##*/}
    bash "$record" "$logs/$case_name-check" "$cc" --check "$source" || true
    bash "$record" "$logs/$case_name-c17" "$cc" "$source" || true
    saved="$scratch/out.preserved.c"
    printf 'original\n' > "$saved"
    bash "$record" "$logs/$case_name-named" "$cc" --emit-c17-to "$saved" "$source" || true
    cp "$saved" "$logs/$case_name-named.output"
    if [[ $(cat "$logs/$case_name-c17.status") == 0 ]]; then
        for mode in 0 2; do
            bash "$record" "$logs/$case_name-gcc-O$mode" gcc -x c -std=c17 -pedantic-errors -Wall -Wextra -Werror "-O$mode" "$logs/$case_name-c17.stdout" -o "$scratch/out.native" &&
                bash "$record" "$logs/$case_name-run-O$mode" "$scratch/out.native"
        done
    fi
done
(cd "$logs" && sha256sum -- *) > "$logs.sha256"
