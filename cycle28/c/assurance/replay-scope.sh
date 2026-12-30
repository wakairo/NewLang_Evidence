#!/usr/bin/env bash
set -euo pipefail
compiler=$(realpath "$1")
spec=$(realpath "$2")
errata=$(realpath "$3")
cd "$(dirname "$0")"
commit=0a4864c91a5b9d7176f55df9ffaa9de554be9e1d
mkdir -p work results
source0=examples/old.nl
source1=examples/new.nl
contract=examples/old.promises.h
context=(--commit "$commit" --contracts check)
scope=("${context[@]}" --compiler "$compiler" --spec "$spec" --errata "$errata" --contract "$contract")
{ time python3 assurance.py "${context[@]}" --header "$contract" --out results/baseline.json "$compiler" work "$source0"; } 2>results/baseline-time.txt
{ time python3 assurance.py "${context[@]}" --base "$source0" --base-header "$contract" --base-record results/baseline.json --header "$contract" --out results/change.json "$compiler" work "$source1"; } 2>results/change-time.txt
python3 verify_scope.py pin "${scope[@]}" --source "$source0" --report results/baseline.json --output results/baseline-pin.json
python3 verify_scope.py compare "${scope[@]}" --source "$source0" --report results/baseline.json --base-pin results/baseline-pin.json --base-report results/baseline.json --output results/same.json
python3 verify_scope.py compare "${scope[@]}" --source "$source1" --report results/change.json --base-pin results/baseline-pin.json --base-report results/baseline.json --output results/delta.json
jq 'del(.items[0])' results/baseline.json >work/missing.json
set +e
python3 verify_scope.py compare "${scope[@]}" --source "$source1" --report results/change.json --base-pin results/baseline-pin.json --base-report work/missing.json --output results/missing.json
status=$?
set -e
test "$status" -eq 2
jq -e '.status == "unknown" and .after == []' results/missing.json
jq -e '[.after[]|select(.function=="sample")|.conditions[]]|index("extern sensor_read") != null' results/delta.json
