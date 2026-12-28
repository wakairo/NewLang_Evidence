#!/bin/bash
# closing.sh COMPILER BASE OUT C R18DIR R19DIR: every number of the closing table for one version; OUT/*.txt. About 20 minutes on 4 cores.
# C: corpus.py of cycle20-summary; R18DIR, R19DIR: the originals of the independent R, unpacked. gcc 14 must be first in PATH.
set -u; H=$(cd "$(dirname "$0")" && pwd); A=$(dirname "$H"); c=$1 b=$2; mkdir -p "$3"; o=$(cd "$3" && pwd) C=$4 r18=$5 r19=$6
python3 "$H/long.py" --write "$o/long" >/dev/null 2>&1; [ -d "$o/nb" ] || python3 "$H/notboth.py" "$c" 1 1000 --jobs 4 --keep "$o/nb" > "$o/notboth.txt" 2>&1
python3 "$H/mem.py" "$c" "$A/cycle17-scale/book.nl" "$A/cycle17-scale/web.nl" "$A/cycle17-scale/twice.nl" "$r19"/pos/L01.pank > "$o/mem.txt" 2>&1; echo mem
[ "$c" = "$b" ] || python3 "$H/refuse.py" "$b" "$c" "$C" "$o/long" "$o/nb" > "$o/refuse.txt" 2>&1; echo refuse
(cd "$A/cycle19-scale" && python3 r40.py "$c" "$r18" "$o/r18" > "$o/r18.txt" 2>&1); echo r18
(cd "$r19" && python3 -I tools/measure.py "$c" "$r19" "$o/r19" > "$o/r19.txt" 2>&1); echo r19
python3 "$H/long.py" run "$c" "$o/long1.json" --jobs 4 > "$o/long1.txt" 2>&1; python3 "$H/long.py" run "$c" "$o/long2.json" --jobs 4 --seeds 4,5,6,7,8 > "$o/long2.txt" 2>&1; echo long
(cd "$A/cycle20-summary" && python3 cover.py run "$c" "$C" BASE-64ecc574.tsv.gz "$o/cover.tsv" > "$o/cover.txt" 2>&1); echo done
