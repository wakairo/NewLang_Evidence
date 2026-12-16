#!/usr/bin/env bash
set -euo pipefail
out=/workspace/scratch/p2297-candidate-chain
toolchain=(/workspace/p1544-6afecbd5/repo/.deps/toolchains/*/*/bin)
export PATH="/workspace/newlang-tools/bin:${toolchain[0]}:$PATH"
export ASAN_OPTIONS=detect_leaks=1:halt_on_error=1
start="$(date +%s)"
while [[ ! -s "$out/final-ctest.status" || ! -s "$out/undefined-ctest.status" ]]; do
    test "$(( $(date +%s) - start ))" -lt 900
    sleep 4
done
test "$(cat "$out/final-ctest.status")" = 0
test "$(cat "$out/undefined-ctest.status")" = 0
test "$(cat "$out/asan-comparison/build.status")" = 0
test "$(git rev-parse HEAD^{tree})" = 34f08858c1be3258941ff87b6ebe453b55ae77b8
root="$(pwd)"
cd "$out/build-address"
status=0
{
    date -u +%FT%TZ
    cat /sys/fs/cgroup/cpu.max
    cat /proc/loadavg
} > "$out/asan-comparison/isolated-environment.txt"
TIMEFORMAT='%R'
{ time timeout 90s \
    python3 -B "$root/tests/p2290/run.py" "$out/asan-comparison/newlangc" \
    "$out/asan-comparison/p2227_observe" "$(command -v clang)" address \
    > "$out/asan-comparison/old.stdout" 2> "$out/asan-comparison/old.stderr"; } \
    2> "$out/asan-comparison/old.secs" || status=$?
printf '%s\n' "$status" > "$out/asan-comparison/old.status"
test "$status" -eq 0
date -u +%FT%TZ > "$out/address-start-recheck.txt"
ctest -R '^p(2287|2290|2297)_' --parallel 1 --output-on-failure \
    > "$out/address-ctest.log" 2>&1 || status=$?
printf '%s\n' "$status" > "$out/address-ctest.status"
date -u +%FT%TZ > "$out/address-end-recheck.txt"
cp Testing/Temporary/LastTest.log "$out/address-ctest-detail.log"
tail -8 "$out/address-ctest.log"
test "$status" -eq 0
python3 -B - "$out" <<'PY'
from pathlib import Path
import re
import sys
out = Path(sys.argv[1])
detail = (out / "address-ctest-detail.log").read_text()
block = re.search(r'Test: p2290_integer_conversions\.integration\n.*?'
                  r'Output:\n-+\n(.*?)<end of output>\nTest time =\s+([\d.]+) sec',
                  detail, re.S)
assert block
old = out / "asan-comparison"
assert (old / "old.stdout").read_text() == block[1]
(old / "candidate.stdout").write_text(block[1])
(old / "candidate.secs").write_text(block[2] + "\n")
print(f"P2290 ASan equivalent output on the previous and candidate builds, "
      f"{(old / 'old.secs').read_text().strip()} s and {block[2]} s")
PY
