#!/usr/bin/env bash
set -euo pipefail
pin=$1
root=$PWD
repo=$(realpath ../repo)
sdk=$(realpath ../repo/.deps/toolchains/debian-13-x86_64-7c9921be7919a10d/newlang-llvm-23.1.3-linux-x64/bin)
export NEWLANG_SDK_ROOT=$(dirname "$sdk")
record=$(realpath ../p2134-next-caller/run-recorded.sh)
logs="$root/repair/raw/llvm-${pin:0:8}"
mkdir "$logs"
scratch=$(mktemp -d /dev/shm/p2155-repair-llvm.XXXXXX)
cleanup() {
    if [[ -f "$scratch/source/.git" ]]; then
        git -C "$repo" worktree remove "$scratch/source"
    fi
    rm -rf -- "$scratch"
}
trap cleanup EXIT
export PATH="$sdk:$PATH"
bash "$record" "$logs/worktree" git -C "$repo" worktree add --detach "$scratch/source" "$pin"
mkdir "$scratch/lib"
ln -s /usr/lib/x86_64-linux-gnu/libxml2.so.2.9.14 "$scratch/lib/libxml2.so"
sha256sum /usr/lib/x86_64-linux-gnu/libxml2.so.2.9.14 > "$logs/system-libxml2.sha256"
bash "$record" "$logs/configure" /workspace/newlang-tools/bin/cmake \
    -S "$scratch/source" -B "$scratch/build" -DNEWLANG_FRONTEND_ONLY=OFF \
    -DBUILD_TESTING=ON -DCMAKE_BUILD_TYPE=Release \
    -DCMAKE_C_COMPILER=/usr/bin/gcc -DCMAKE_CXX_COMPILER=/usr/bin/g++ \
    "-DCMAKE_EXE_LINKER_FLAGS=-L$scratch/lib" \
    -DPython3_EXECUTABLE=/workspace/newlang-tools/bin/python3
bash "$record" "$logs/build" /workspace/newlang-tools/bin/cmake \
    --build "$scratch/build" --target llvm_smoke -j1
bash "$record" "$logs/ctest" /workspace/newlang-tools/bin/ctest \
    --test-dir "$scratch/build" --output-on-failure -R '^llvm[.]c_api$'
cat "$logs/ctest.stdout"
