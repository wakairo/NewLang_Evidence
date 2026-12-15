#!/usr/bin/env bash
set -euo pipefail

mode=$1
repo=$(realpath "$2")
out=$(realpath -m "$3")
build=$(realpath -m "$4")
toolchain=(/workspace/p1544-6afecbd5/repo/.deps/toolchains/*/*/bin)
export PATH="/workspace/newlang-tools/bin:${toolchain[0]}:$PATH"
export PYTHONDONTWRITEBYTECODE=1
mkdir -p "$out"
cd "$repo"
export ASAN_OPTIONS=detect_leaks=1:halt_on_error=1
export UBSAN_OPTIONS=halt_on_error=1:print_stacktrace=1
targets=(newlangc p2227_observe p2119_owned p694_fault_test p2277_range_work p2234_owned)
build_type=RelWithDebInfo
if [[ "$mode" = none ]]; then
    build_type=Release
    targets+=(p605_public_probe p634_ended_root_gate p1117_probe p1117_c217_lineage
              p1208_roles p1208_oom p1193_roles p1673_probe p1492_probe p990_oom)
fi
{
    date -u +'%FT%TZ'
    git log -1 --format='%H%n%T%n%P'
    git status --short --branch
    cmake --version | head -n 1
    gcc --version | head -n 1
    clang-23 --version | head -n 1
    printf '%s\n' "$mode" "$build_type" "${targets[@]}"
} >"$out/context.log"
cmake -S . -B "$build" -DNEWLANG_FRONTEND_ONLY=ON -DCMAKE_C_COMPILER=/usr/bin/gcc \
    "-DCMAKE_BUILD_TYPE=$build_type" "-DNEWLANG_SANITIZER=$mode" >"$out/configure.log" 2>&1
cmake --build "$build" --parallel 4 --target "${targets[@]}" >"$out/build.log" 2>&1
sha256sum "$build/newlangc" "$build/p2227_observe" "$build/p2277_range_work" >"$out/binaries.sha256"
ctest --test-dir "$build" --show-only=json-v1 >"$out/inventory.json"
python3 -B - "$mode" "$build" "$out" <<'PY'
import json
import os
from pathlib import Path
import re
import sys

mode, path, out = sys.argv[1:]
build, out = Path(path), Path(out)
previous = Path("/workspace/scratch/p2277/evidence/shared-bool-repair/candidate/ctest-normal.log")
names = set(re.findall(r"\bp\d+_\S+\.(?:integration|unit)", previous.read_text()))
names.update(("p2227_route7.integration", "p2282_normal_facts.integration",
              "p2282_normal_facts_rollback.unit", "p2282_normal_facts_named_output.unit"))
assert len(names) == 41, names
if mode != "none":
    names = {n for n in names if re.match(r"^p(?:2227|2234|2260|2271|2277|2282)_", n)}
    assert len(names) == 24, names
inventory = json.loads((out / "inventory.json").read_bytes())["tests"]
selection = [test for test in inventory if test["name"] in names]
assert {test["name"] for test in selection} == names
required = set()
for test in selection:
    for arg in map(Path, test["command"]):
        if arg.parent == build and (build / "CMakeFiles" / (arg.name + ".dir")).is_dir():
            required.add(arg)
if mode == "none":
    required.add(build / "p1193_roles")
    required.add(build / "p990_oom")
for dependency in required:
    assert dependency.is_file() and os.access(dependency, os.X_OK), dependency
(out / "targets.txt").write_text("\n".join(sorted(path.name for path in required)) + "\n")
(out / "selection.json").write_text(json.dumps(selection, indent=2) + "\n")
(out / "selection.txt").write_text("\n".join(test["name"] for test in selection) + "\n")
PY
ctest --test-dir "$build" --parallel 3 -VV --tests-from-file "$out/selection.txt" >"$out/ctest.log" 2>&1
prior=/workspace/scratch/p2277/evidence/shared-bool-repair
"$build/p2277_range_work" "$repo/tests/p2277/shared-bool.pank" >"$out/shared-bool.work.log" 2>&1
"$build/p2277_range_work" "$prior/selected/independent.pank" >"$out/independent.work.log" 2>&1
if [[ "$mode" = none ]]; then
    bash scripts/check-format.sh >"$out/format.log" 2>&1
    git diff HEAD^ HEAD --check
    python3 -B tests/p2282/normal_facts.py "$build/newlangc" "$build/p2227_observe" \
        "$(command -v clang-23)" none >"$out/clang-matrix.log" 2>&1
fi
