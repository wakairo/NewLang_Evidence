#!/usr/bin/env bash
set -euo pipefail
compiler=$(realpath "${1:?newlangc}")
originals=$(realpath "${2:?固定した第21回の原本}")
out=$(realpath -m "${3:?結果出力先}")
cd "$(dirname "$(realpath "$0")")"
window=../../audit22/window
mkdir -p "$out"
bash "$window/run.sh" "$compiler" "$originals" "$out/window" > "$out/window.log" 2>&1
python3 measure.py "$out" "$compiler" "$window/reference.c"
