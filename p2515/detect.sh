# bash detect.sh COMPILER...: which sets see a weakened compiler. Columns: fixed tests failing, T's pairs, F's loops, F's entry.
A=/tmp/t11/archive/cycle11-loops-fields
for c in "$@"; do
l=$(python3 /tmp/lt.py $c 2>/dev/null | grep -c ' want ')
t=$(python3 $A/uncalled.py $c /tmp/t12/archive/cycle12-loops/shapes-public.jsonl | head -1 | grep -o "'ACCEPTED': [0-9]*"; python3 $A/uncalled.py $c $A/{loops,places}-public.jsonl | head -1 | grep -o "'ACCEPTED': [0-9]*")
f=$(cd /tmp/f16/f2516; python3 loops.py $c 2>&1 | grep -c '^!!!'); e=$(python3 /tmp/entry.py $c | grep -c '!!!')
echo $(basename $(dirname $c))/$(basename $c) fixed $l T $t F $f entry $e
done
