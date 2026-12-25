#!/bin/bash
# Every probe for one integrated candidate: bash all.sh newlangc first-unused-seed
# Accepted bad programs are printed; the last line of each block is the verdict of that tool.
B=$1; S=$2; cd "$(dirname "$0")"; mkdir -p /tmp/w/r
echo "== known"; for f in arm-leak/{p1,rem_run,div_run,rem,div,callee_noret,loop_other_break,cr1,cr2,cr3,cr4,br1}.nl span-review/*_bad.nl knot.nl; do $B --check $f >/dev/null 2>&1 && echo "FALSEACCEPT $f"; done
python3 relation-review/cp.py $B | grep "/bad" | grep -w OK && echo "FALSEACCEPT cp"
for f in arm-leak/ok1.nl span-review/*_ok.nl; do $B --check $f >/dev/null 2>&1 || echo "refused good $f"; done
echo "== ovl"; COMPILER=$B python3 ovl.py | grep "/bad | OK"
echo "== shapes"; (cd span-review; python3 shapes.py $B | grep "/bad | OK"; python3 none_empty.py $B | grep "/bad.*'OK")
echo "== arm2"; SEC=60 python3 arm2.py $S $((S+20000)) $B | tail -1
echo "== rel"; SEC=40 FORM=span python3 rel.py $S $((S+20000)) $B | tail -1
echo "== alias"; SEC=60 NAT=1 python3 alias.py $S $((S+20000)) $B | grep -E "FALSE|DIFFERS|CCFAIL|EMIT|CRASH"
