#!/usr/bin/env bash
set -euo pipefail
mode=$1
pin=$2
base=$3
root=$PWD
repo=$(realpath ../repo)
record=$(realpath ../p2134-next-caller/run-recorded.sh)
cmake=/workspace/newlang-tools/bin/cmake
ctest=/workspace/newlang-tools/bin/ctest
python=/workspace/newlang-tools/bin/python3
sdk=$(realpath ../repo/.deps/toolchains/debian-13-x86_64-7c9921be7919a10d/newlang-llvm-23.1.3-linux-x64/bin)
logs="$root/raw/$mode-${pin:0:8}"
mkdir "$logs"
scratch=$(mktemp -d "/dev/shm/p2155-$mode.XXXXXX")
cleanup() {
    if [[ -f "$scratch/source/.git" ]]; then
        git -C "$repo" worktree remove "$scratch/source"
    fi
    rm -rf -- "$scratch"
}
trap cleanup EXIT
mkdir "$scratch/tmp"
export TMPDIR="$scratch/tmp" PATH="$sdk:$PATH"
case "$mode" in
    full) host=/usr/bin/gcc; sanitizer=none; config=Release; parallel=4 ;;
    asan) host="$sdk/clang"; sanitizer=address; config=Debug; parallel=2
        export ASAN_OPTIONS=detect_leaks=1:halt_on_error=1 ;;
    ubsan) host="$sdk/clang"; sanitizer=undefined; config=Debug; parallel=2
        export UBSAN_OPTIONS=print_stacktrace=1:halt_on_error=1 ;;
    *) exit 2 ;;
esac
bash "$record" "$logs/worktree" git -C "$repo" worktree add --detach "$scratch/source" "$pin"
bash "$record" "$logs/pin" git -C "$scratch/source" show -s --format='%H%n%T%n%P%n%cI'
mkdir -p "$scratch/build/.cmake/api/v1/query"
touch "$scratch/build/.cmake/api/v1/query/codemodel-v2"
bash "$record" "$logs/configure" "$cmake" -S "$scratch/source" -B "$scratch/build" \
    -DNEWLANG_FRONTEND_ONLY=ON -DBUILD_TESTING=ON "-DCMAKE_BUILD_TYPE=$config" \
    "-DCMAKE_C_COMPILER=$host" "-DNEWLANG_SANITIZER=$sanitizer" "-DPython3_EXECUTABLE=$python"
if [[ "$mode" == full ]]; then
    targets=()
    selection=()
else
    targets=(--target newlangc p2155_owned p2150_owned p2146_owned p2119_owned
        p2127_probe p2127_registration p974_driver
        p1117_probe p1208_roles p1193_roles p1304_cli_oom p605_public_probe
        p634_ended_root_gate p713_gate_test p713_public_probe p718_gate_test
        p718_public_probe p990_oom)
    selection=(-R '^(p2155_|p2150_|p2146_|p2143_|p2140_|p2137_|p2119_|p2127_|p1304_(native|named_failure|prior_C17)|p1117_native|p1208_(native|negative)[.]|p605_|p634_|p2032_registered_writer_octet[.])')
fi
bash "$record" "$logs/build" "$cmake" --build "$scratch/build" -j"$parallel" "${targets[@]}"
bash "$record" "$logs/compiler" sha256sum "$scratch/build/newlangc"
bash "$record" "$logs/inventory" "$ctest" --test-dir "$scratch/build" --show-only=json-v1 "${selection[@]}"
if [[ "$mode" == full ]]; then
    bash "$record" "$logs/impact" "$python" -B "$root/impact.py" "$scratch/source" "$scratch/build" \
        "$base" "$pin" "$logs/inventory.stdout" "$logs"
    bash "$record" "$logs/repair-impact" "$python" -B "$root/impact.py" \
        "$scratch/source" "$scratch/build" \
        4df1de72eab6c4be988021d57550312c0eb21015 "$pin" \
        "$logs/inventory.stdout" "$logs/repair-selection"
fi
status=0
bash "$record" "$logs/ctest" "$ctest" --test-dir "$scratch/build" "${selection[@]}" \
    --parallel "$parallel" --output-on-failure --output-junit "$logs/junit.xml" || status=$?
tail -26 "$logs/ctest.stdout"
"$python" -B - "$logs" <<'PY_COUNT'
import json
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

folder = Path(sys.argv[1])
wanted = {x["name"] for x in json.loads((folder / "inventory.stdout").read_text())["tests"]}
cases = {x.attrib["name"]: x for x in ET.parse(folder / "junit.xml").iter("testcase")}
failures = sorted(name for name, test in cases.items() if test.find("failure") is not None)
skipped = sorted(name for name, test in cases.items() if test.find("skipped") is not None)
record = dict(registered=len(wanted), executed=len(cases) - len(skipped),
              missing=sorted(wanted - cases.keys()), skipped=skipped, failures=failures)
(folder / "execution.json").write_text(json.dumps(record, indent=2) + "\n")
print(record)
PY_COUNT
exit "$status"
