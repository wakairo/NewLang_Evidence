#!/bin/bash
# closing.sh OLD NEW SETS CORPUS OLD.tsv OUT: the closing numbers of cycle 21 for the last candidate NEW against OLD (main 8df83439). About 35 minutes; gcc 14 first in PATH; nothing else running.
# 1 the practical goals, one at a time: check, and writing C   2 the five points on the fixed set   3 new random programs, each with the seed it prints
set -u; O=$1; N=$2; S=$3; C=$4; T=$5; D=$6; H=$(cd "$(dirname "$0")" && pwd); mkdir -p "$D"; seed(){ python3 -c "import secrets;print(secrets.randbelow(10**6))"; }
python3 "$H/goal.py" "$O" "$N" "$S" > "$D/goal.txt"
python3 "$H/five.py" measure "$N" "$S" "$C" "$D/new.tsv"; python3 "$H/five.py" compare "$O" "$N" "$T" "$D/new.tsv" "$S" "$C" | grep -v '(private)' > "$D/five.txt"
s=$(seed); { echo "seed $s"; (cd "$H/../cycle20-summary" && python3 nearlimit.py "$O" "$N" $s 60); } > "$D/nearlimit.txt" 2>&1
s=$(seed); { echo "seed $s"; python3 "$H/chain.py" "$O,$N" $s 400; } > "$D/chain.txt" 2>&1
s=$(seed); { echo "seed $s"; python3 "$H/places.py" "$N" $s 1500 --base "$O"; } > "$D/places.txt" 2>&1
s=$(seed); { echo "seed $s"; for o in "" --stale --big; do echo "== $o"; python3 "$H/entry.py" "$N" "$O" $s 300 $o; done; } > "$D/entry.txt" 2>&1
s=$(seed); { echo "seed $s"; python3 "$H/checkemit.py" "$N" places:$s:400 chain:$s:400 entry:$s:400; } > "$D/checkemit.txt" 2>&1
s=$(seed); { echo "seed $s"; python3 "$H/relies.py" "$N" $s 400; } > "$D/relies.txt" 2>&1
s=$(seed); { echo "seed $s"; python3 "$H/deadowner.py" "$O" "$N" $s 1000; } > "$D/deadowner.txt" 2>&1
