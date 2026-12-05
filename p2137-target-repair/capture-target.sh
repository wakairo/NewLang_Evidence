#!/usr/bin/env bash
set -euo pipefail
task=$PWD
phase=$1
pin=$2
record="$PWD/../../p2134-next-caller/run-recorded.sh"
compiler_tools="$PWD/../../repo/.deps/toolchains/debian-13-x86_64-7c9921be7919a10d/newlang-llvm-23.1.3-linux-x64/bin"
clang="$(realpath "$compiler_tools/clang")"
cmake="$PWD/../../p1863-repair-af098e9f/tools/cmake/data/bin/cmake"
logs="$PWD/raw/$phase"
mkdir -p "$logs"
scratch=$(mktemp -d "/dev/shm/p2137-abi-$phase.XXXXXX")
trap 'rm -rf -- "$scratch"' EXIT
mkdir -p "$scratch/source" "$scratch/temp"
export TMPDIR="$scratch/temp"
git -C source archive "$pin" CMakeLists.txt cmake include src tests | tar -x -C "$scratch/source"
bash "$record" "$logs/pin" git -C source show -s --format='%H%n%T%n%P' "$pin"
bash "$record" "$logs/configure" "$cmake" -S "$scratch/source" -B "$scratch/build" -DNEWLANG_FRONTEND_ONLY=ON -DBUILD_TESTING=OFF -DCMAKE_BUILD_TYPE=Release -DCMAKE_C_COMPILER=/usr/bin/gcc
bash "$record" "$logs/build" "$cmake" --build "$scratch/build" --parallel 5 --target newlangc
cc="$scratch/build/newlangc"
bash "$record" "$logs/cc-digest" sha256sum "$cc"
bash "$record" "$logs/clang-version" "$clang" --version
target=(--target=i386-unknown-linux-gnu -ffreestanding -std=c17 -pedantic-errors -Wall -Wextra -Werror)
bash "$record" "$logs/abi-i386" "$clang" "${target[@]}" -c "$task/controls/abi-i386.c" -o "$scratch/probe.o"
for source in "$task/controls/usize-above-u32.nl" "$scratch/source/tests/p2137/two.nl"; do
    label=${source##*/}
    label=${label%.nl}
    bash "$record" "$logs/$label-check" "$cc" --check "$source"
    bash "$record" "$logs/$label-c17" "$cc" "$source"
    bash "$record" "$logs/$label-named" "$cc" --emit-c17-to "$scratch/$label.c" "$source"
    cmp "$logs/$label-c17.stdout" "$scratch/$label.c"
    if [[ "$phase" != old && "$label" == usize-above-u32 ]]; then
        python3 -B - "$scratch/source/tests/p2137" "$scratch/$label.c" "$scratch/traced.c" <<'TRACER'
from pathlib import Path
import sys
sys.path.insert(0, sys.argv[1])
from run import trace_code
Path(sys.argv[3]).write_text(trace_code(Path(sys.argv[2]).read_text(), ("keep_position", "main")))
TRACER
    fi
    for opt in 0 2; do
        object="$scratch/$label-O$opt-narrow.o"
        status=0
        bash "$record" "$logs/$label-O$opt-narrow" "$clang" "${target[@]}" "-O$opt" -c "$scratch/$label.c" -o "$object" || status=$?
        if [[ "$phase" == old || "$label" == two ]]; then
            test "$status" = 0
            bash "$record" "$logs/$label-O$opt-elf" readelf -h "$object"
            rg -q 'ELF32' "$logs/$label-O$opt-elf.stdout"
        else
            test "$status" = 1
            test ! -e "$object"
            rg -q 'NewLang usize target mismatch' "$logs/$label-O$opt-narrow.stderr"
        fi
        bash "$record" "$logs/$label-O$opt-native-build" "$clang" -std=c17 -Wall -Wextra -Werror -pedantic-errors "-O$opt" "$scratch/$label.c" -o "$scratch/native"
        bash "$record" "$logs/$label-O$opt-native-run" "$scratch/native"
        if [[ "$phase" != old && "$label" == usize-above-u32 ]]; then
            bash "$record" "$logs/$label-O$opt-trace-build" "$clang" -std=c17 -Wall -Wextra -Werror -pedantic-errors "-O$opt" "$scratch/traced.c" -o "$scratch/native-trace"
            bash "$record" "$logs/$label-O$opt-trace-run" "$scratch/native-trace"
            printf '%s\n' "call main" "local 4294967329" "local 255" "call keep_position 4294967329 255" "return keep_position 4294967329" "local 4294967329" "local 4294967329" | cmp "$logs/$label-O$opt-trace-run.stdout"
        fi
    done
done
(cd "$logs" && sha256sum -- *) > "$logs.sha256"
