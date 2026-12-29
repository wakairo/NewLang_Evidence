#!/usr/bin/env bash
set -euo pipefail
compiler=$(realpath "${1:?newlangcの場所}")
out=$(realpath -m "${2:?測定結果の場所}")
cd "$(dirname "$(realpath "$0")")"
mkdir -p "$out"

sed 's/store(state, index);/store(state, usize(0));/' lookup.nl > "$out/disjoint.nl"
sed 's/len(samples) - usize(1)/len(samples)/' lookup.nl > "$out/changed-bound.nl"
sha256sum "$compiler" lookup.nl "$out/disjoint.nl" "$out/changed-bound.nl"
python3 prove.py

for variant in baseline disjoint; do
  target="$out/$variant"
  mkdir -p "$target"
  src=lookup.nl
  if [ "$variant" = disjoint ]; then src="$out/disjoint.nl"; fi
  "$compiler" --check "$src"
  "$compiler" --audit-summaries "$src" > "$target/audit.jsonl"
  "$compiler" --emit-c-library "$target/library" "$src"
  gcc-14 -std=c17 -pedantic-errors -O2 -I"$target" drive.c reference.c "$target/library.c" -o "$target/drive"
  printf '%s\n' "$variant"
  "$target/drive"
done

if "$compiler" --check "$out/changed-bound.nl" > "$out/changed-bound.check" 2>&1; then
  printf '%s\n' '長さへの置換をCHECKが受理しました。' >&2
  exit 1
fi
if "$compiler" --emit-c-library "$out/changed-bound" "$out/changed-bound.nl" > "$out/changed-bound.emit" 2>&1; then
  printf '%s\n' '長さへの置換をC生成が受理しました。' >&2
  exit 1
fi
test ! -e "$out/changed-bound.c"
head -n 1 "$out/changed-bound.check" "$out/changed-bound.emit"
