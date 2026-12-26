#!/bin/bash
# calls.sh bin input: how often the program calls the library, from callgrind
for v in "wc.call_Pank -Lmw byte_class" "wc.value_Pank -Lmw byte_class_value" "wc.range_Pank -Lmw wc_run" "fold.call_Pank -w20 adjust_column_core" "fold.range_Pank -w20 fold_run"; do
  set -- "$1" "$2" $v; o=$(mktemp)
  LC_ALL=C.UTF-8 valgrind --tool=callgrind --callgrind-out-file=$o "$1/$3" $4 "$2" >/dev/null 2>&1
  # inclusive cost and calls of the entry
  python3 -I - "$o" "$5" "$3" <<'P'
import re,sys
ids={}; calls=cost=0; cur=None; lines=open(sys.argv[1]).read().splitlines()
for i,l in enumerate(lines):
    m=re.match(r'(c?fn)=\((\d+)\)(?: (.*))?',l)
    if m:
        if m[3]: ids[m[2]]=m[3]
        if m[1]=='cfn': cur=ids[m[2]]
    m=re.match(r'calls=(\d+)',l)
    if m and cur==sys.argv[2]: calls+=int(m[1]); cost+=int(lines[i+1].split()[-1])
print(f'{sys.argv[3]:18} {calls:9} calls, {cost/max(calls,1):8.1f} instructions a call inside')
P
  rm $o; set -- "$1" "$2"
done
