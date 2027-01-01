#!/bin/bash
# sets.sh CAND OUT: the quick sets, before/after
C=$1; O=$2; B=/home/user/build/base34; mkdir -p $O; export PATH=/tmp/gbin:$PATH
( cd /home/user/f2/f2665
for t in neg34 govern34 run giveback69 sel69; do python3 $t.py $C > $O/$t 2>&1; done
for t in lost69 loop69 givenknown69; do python3 $t.py $B $C > $O/$t 2>&1; done ) &
( cd /home/user/t38/archive/cycle33-sets
for t in carried beside; do python3 $t.py $C $B --run > $O/$t 2>&1; done
python3 table.py $C $B > $O/table 2>&1; TAIL=1 python3 table.py $C $B > $O/tail 2>&1 ) &
( cd /home/user; python3 cmp.py $B $C corpus.txt > $O/corpus 2>&1 )
wait; echo done > $O/done
