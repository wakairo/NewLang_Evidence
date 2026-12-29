#!/usr/bin/env bash
set -euo pipefail
compiler=$(realpath "${1:?newlangc}")
originals=$(realpath "${2:?固定した原本の場所}")
out=$(realpath -m "${3:?結果出力先}")
cd "$(dirname "$(realpath "$0")")"
mkdir -p "$out"
patch --batch --silent -o "$out/window-bridge.nl" ../candidate/monthly-report.nl window.patch
python3 ../candidate/assemble.py "$originals" "$out/window.nl" --bridge "$out/window-bridge.nl"
python3 - "$originals/good/G02.nl" "$out" <<'PY'
from pathlib import Path
import re
import sys

source = Path(sys.argv[1]).read_text().split("fn sample_text()", 1)[1].split("\n}", 1)[0]
csv = bytes(map(int, re.findall(r"u8\((\d+)\)", source)))
assert len(csv) == 384
december = csv.rstrip(b"\n") + b"\n2026-12-31,meals,0.01,last day\n"
out = Path(sys.argv[2])
(out / "original.csv").write_bytes(csv)
(out / "december.csv").write_bytes(december)
PY
printf '%s\n' 'SHA-256'
sha256sum "$compiler" "$out/window.nl" "$out/original.csv" "$out/december.csv"
awk 'NF && $0 !~ /^[[:space:]]*\/\// { n++ } END { print "Nonblank, noncomment Pank lines:", n }' "$out/window.nl"
TIMEFORMAT='%3R s wall, %3U s user, %3S s sys'
run() {
  printf '\n%s\n' "$1"
  shift
  time "$@"
}

run 'Pank CHECK' "$compiler" --check "$out/window.nl"
run 'Pank C17 library generation' "$compiler" --emit-c-library "$out/library" "$out/window.nl"
run 'Pank normal C17 generation' "$compiler" --emit-c17-to "$out/window.c" "$out/window.nl"
run 'Pank normal native build' gcc-14 -std=c17 -O2 -pedantic-errors "$out/window.c" -o "$out/window"
run 'Pank normal native run, original full-year fixture' "$out/window"
run 'C reference build' gcc-14 -std=c17 -O2 -pedantic-errors -c reference.c -o "$out/reference.o"
run 'Pank/C paired native build' gcc-14 -std=c17 -O2 -pedantic-errors -I"$out" drive.c "$out/reference.o" "$out/library.c" -o "$out/drive"
run 'Paired native run' "$out/drive" "$out/original.csv" "$out/december.csv"
run 'Paired ASan/UBSan build' gcc-14 -std=c17 -O1 -g -pedantic-errors -I"$out" -fsanitize=address,undefined -fno-sanitize-recover=all drive.c reference.c "$out/library.c" -o "$out/drive.san"
ASAN_OPTIONS=detect_leaks=1
export ASAN_OPTIONS
run 'Paired ASan/UBSan and leak detection run' "$out/drive.san" "$out/original.csv" "$out/december.csv"
