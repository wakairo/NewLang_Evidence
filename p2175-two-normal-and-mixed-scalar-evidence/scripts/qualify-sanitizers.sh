#!/usr/bin/env bash
set -euo pipefail

product_area=$(cd -- "$(dirname -- "$0")" && pwd)
source "$product_area/../source/.deps/activate.sh"
export PATH="/workspace/newlang-tools/bin:$PATH"
source_tree="$product_area/source"
head_sha=$(git -C "$source_tree" rev-parse HEAD)
test "$head_sha" = cdb458e70a6ceb41c99a9aa06520246df4a3fca5
raw="$product_area/raw/${head_sha:0:7}"
test -z "$(git -C "$source_tree" status --porcelain)"
mapfile -t build_targets < "$raw/sanitizer-preselection-targets.txt"
action="$1"
shift
[[ "$action" == build || "$action" == test || "$action" == sweep ]]

for sanitizer in "$@"; do
    [[ "$sanitizer" == address || "$sanitizer" == undefined ]]
    output="$raw/$sanitizer"
    if [[ "$action" == build ]]; then
        build_dir=$(mktemp -d "/tmp/p2175-complete-scalar-$sanitizer.XXXXXX")
        mkdir "$output"
        printf '%s\n' "$build_dir" > "$output/build-path.txt"
        cmake -S "$source_tree" -B "$build_dir" -DNEWLANG_FRONTEND_ONLY=ON \
            -DCMAKE_BUILD_TYPE=Debug "-DCMAKE_C_COMPILER=$NEWLANG_SDK_ROOT/bin/clang" \
            "-DNEWLANG_SANITIZER=$sanitizer" \
            "-DPython3_EXECUTABLE=/workspace/newlang-tools/bin/python3" \
            "-DCMAKE_PROJECT_INCLUDE=$source_tree/cmake/independent-r-tests-hook.cmake" \
            > "$output/configure.log" 2>&1
        cmake --build "$build_dir" --parallel "${P2175_BUILD_JOBS:-4}" \
            --target "${build_targets[@]}" > "$output/build.log" 2>&1
        ctest --test-dir "$build_dir" --tests-from-file "$raw/sanitizer-preselection-tests.txt" \
            --show-only=json-v1 > "$output/selected.json"
        sha256sum "$build_dir/newlangc" "$build_dir/p2175_owned" "$build_dir/p990_oom" \
            > "$output/binary.sha256"
        printf 'Built %s at %s\n' "$sanitizer" "$(date -u +%FT%TZ)"
        continue
    fi
    read -r build_dir < "$output/build-path.txt"
    sha256sum --check "$output/binary.sha256"
    if [[ "$action" == test ]]; then
        ctest --test-dir "$build_dir" --tests-from-file "$raw/sanitizer-preselection-tests.txt" \
            --no-tests=error --parallel "${P2175_TEST_JOBS:-3}" --output-on-failure \
            --output-junit "$output/junit.xml" > "$output/ctest.log" 2>&1
        /workspace/newlang-tools/bin/python3 -B "$product_area/../count-ctest.py" \
            "$raw/sanitizer-preselection-tests.txt" "$output/junit.xml" "$output/execution.json"
        tail -n 5 "$output/ctest.log"
        continue
    fi

    for name in return-both-updates mixed-return; do
        if [[ "$name" == return-both-updates ]]; then
            input="$source_tree/tests/p2175/$name.nl"
        else
            input="$product_area/../raw/qualification-repaired/gate-original/tests/r-trial8-check-if/$name.nl"
        fi
        ASAN_OPTIONS=detect_leaks=1:halt_on_error=1 \
        UBSAN_OPTIONS=halt_on_error=1:print_stacktrace=1 \
            "$build_dir/p2119_owned" rollback "$input" > "$output/$name-rollback.log" 2>&1
    done
done
