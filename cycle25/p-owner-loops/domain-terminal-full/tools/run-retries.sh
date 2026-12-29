#!/usr/bin/env bash
set -eu

cd /workspace/scratch/cycle25-loop-lab/integrated-b9575be3
records=$PWD
source_tree=/workspace/scratch/cycle25-p2-integration-full-src
test_build=/workspace/scratch/cycle25-p2-integration-full-build
ctest=/workspace/NewLang_Compiler/.venv/bin/ctest
receipt=/workspace/scratch/cycle22-p-archive/cycle22/track-p/tool/check-ctest-receipt.py

test "$(git -C "$source_tree" rev-parse HEAD)" = b9575be3a15a33a664e8d3190246cafc4bed8dac
test "$(git -C "$source_tree" rev-parse 'HEAD^{tree}')" = 2f29711e9723bf1a2e4b0af645adb8c1f7ed0f9e
test -z "$(git -C "$source_tree" status --porcelain --untracked-files=no)"
sha256sum -c compiler.sha256
cmp newlang_source_identity.h "$test_build/identity/newlang_source_identity.h"
gzip -t LastTest.log.gz LastTestsFailed.log.gz CTestCostData.txt.gz

source /workspace/scratch/cycle7-p/.deps/activate.sh
export LIBRARY_PATH="/workspace/scratch/cycle7-p-evidence/link${LIBRARY_PATH:+:$LIBRARY_PATH}"
"$ctest" --test-dir "$test_build" --show-only=json-v1 > registry.before-retries.json
cmp registry.json registry.before-retries.json

python3 -B "$records/prepare-retries.py"
overall=0
for group in timeout stale-output; do
    folder="$records/retry-$group"
    if test ! -d "$folder"; then
        continue
    fi
    pattern=$(<"$folder/selection.regex")
    cp "$records/run-guarded.py" "$folder/run-guarded.py"
    status=0
    python3 -B "$folder/run-guarded.py" ctest nice -n 3 "$ctest" --test-dir "$test_build" \
        --parallel 1 --no-tests=error --output-on-failure -R "$pattern" || status=$?
    printf 'ctest\t%s\n' "$status" > "$folder/exits.tsv"
    gzip -c "$test_build/Testing/Temporary/LastTest.log" > "$folder/LastTest.log.gz"
    receipt_status=0
    python3 -B "$receipt" "$records/registry.json" "$folder/ctest.log" "$folder/tests.tsv" \
        --select "$pattern" || receipt_status=$?
    printf 'receipt\t%s\n' "$receipt_status" >> "$folder/exits.tsv"
    if (( status || receipt_status )); then
        overall=1
    fi
done

sha256sum -c compiler.sha256
cmp newlang_source_identity.h "$test_build/identity/newlang_source_identity.h"
"$ctest" --test-dir "$test_build" --show-only=json-v1 > registry.after-retries.json
cmp registry.json registry.after-retries.json
exit "$overall"
