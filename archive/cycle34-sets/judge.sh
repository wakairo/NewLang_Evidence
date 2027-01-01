#!/bin/bash
# judge.sh OLD NEW WORK PUBLIC TESTS OUT: one candidate of cycle 34 (#2678) against OLD (main 5b1a13b0). WORK, PUBLIC as for ../cycle33-sets/judge.sh; TESTS = the directory tests of the compiler. gcc 14 first in PATH.
# First the new sets and the summaries (about 3 minutes), then every fixed set of cycle 33 (about 9). Without QUICK=1 also the 43,422 programs (time, memory, places) and the C of 41,357: BASE5=the .tsv of OLD (five.py measure).
set -u; O=$1; N=$2; W=$3; P=$4; T=$5; D=$6; H=$(cd "$(dirname "$0")" && pwd); mkdir -p "$D"
python3 "$H/regress.py" "$N" > "$D/regress.txt"; python3 "$H/exits.py" "$N" --run > "$D/exits.txt"; python3 "$H/arms.py" "$N" --run > "$D/arms.txt"; python3 "$H/outer.py" "$N" "$O" --run > "$D/outer.txt"; python3 "$H/changes.py" --check "$N" > "$D/changes.txt"; python3 "$H/told.py" "$N" "$O" "$T" > "$D/told.txt"
python3 "$H/mix.py" "$N" 1 4000 "$O" --run 4 > "$D/mix.txt"
echo "--- five points and lines, short"; grep -hE "WRONG|^LOST|^heap|^ptr: right|SPLIT|passes:|differ|^run|real reason|not as said|CONTROL|^\| (shared|extra|pair|link)" "$D"/{regress,exits,arms,outer,changes,told,mix}.txt | cut -c1-260; grep '^| /' "$D/told.txt"
[ "${NEWONLY:-}" ] && exit; QUICK=${QUICK:-} bash "$H/../cycle33-sets/judge.sh" "$O" "$N" "$W" "${BASE5:-none}" "$P" "$D/c33"
grep -hE "WRONG|LOST|new differences" "$D"/c33/*.txt | cut -c1-260
