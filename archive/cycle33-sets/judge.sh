#!/bin/bash
# judge.sh OLD NEW WORK BASE5.tsv PUBLIC OUT: one candidate against the start, the lines of #2665. WORK has sets and C (../cycle21-sets/setup.sh). gcc 14 first in PATH. First the quick half (about 3 minutes); then the
# fixed 43,422 programs and the C of 41,357 (about 30 minutes). Stop at one wrong acceptance. The random programs of ../cycle21-sets (places, chain, entry, relies, wholes, deadowner, checkemit) go beside it: closing.sh.
set -u; O=$1; N=$2; W=$3; B=$4; P=$5; D=$6; H=$(cd "$(dirname "$0")" && pwd); mkdir -p "$D"; E=$H/results/a674fc06
python3 "$H/rewrite.py" "$D/set" > "$D/rewrite.txt"; cmp "$D/set/LIST.tsv" "$H/results/LIST.tsv" || exit 1
python3 "$H/measure.py" "$N" "$D/set" "$D/rewrite.tsv"; zcat "$E/rewrite.tsv.gz" > "$D/base.tsv"; python3 "$H/measure.py" --report "$D/rewrite.tsv" "$D/base.tsv" >> "$D/rewrite.txt"
python3 "$H/changed.py" "$D/changed" > "$D/changed.txt"; cmp "$D/changed/LIST.tsv" "$H/results/changed-LIST.tsv" || exit 1; python3 "$H/changed.py" --measure "$N" "$D/changed" "$D/changed.tsv"; zcat "$E/changed.tsv.gz" > "$D/changed-base.tsv"; python3 "$H/changed.py" --report "$D/changed.tsv" "$D/changed-base.tsv" >> "$D/changed.txt"
python3 "$H/table.py" "$N" --run > "$D/table.txt"; python3 "$H/carried.py" "$N" "$O" --run > "$D/carried.txt"; python3 "$H/beside.py" "$N" "$O" --run > "$D/beside.txt"; TAIL=1 python3 "$H/table.py" "$N" "$O" > "$D/table-tail.txt"; python3 "$H/late.py" "$N" "$O" > "$D/late.txt"
python3 "$H/types_run.py" "$N" "$H/results/mtypes-used.py" "$D/types" > "$D/types.txt"; s=$(python3 -c "import secrets;print(secrets.randbelow(10**6)*1000)"); { echo "seeds from $s"; python3 "$H/nested.py" "$N" "$D/nested" "$s" 300; } > "$D/nested.txt"; rm -rf "$D/nested"
python3 "$H/lines.py" public "$N" "$P" > "$D/public.txt"; [ "${QUICK:-}" ] && exit
python3 "$H/../cycle21-sets/five.py" measure "$N" "$W/sets" "$W/C" "$D/five.tsv"; python3 "$H/../cycle21-sets/five.py" compare "$O" "$N" "$B" "$D/five.tsv" "$W/sets" "$W/C" | grep -v '(private)' > "$D/five.txt"
python3 "$H/lines.py" "$O" "$N" "$B" "$D/five.tsv" "$W/sets" "$W/C" > "$D/lines.txt"; python3 "$H/../cycle20-sets/same.py" "$O" "$N" "$W/C" "$D/same.tsv" > "$D/same.txt"
