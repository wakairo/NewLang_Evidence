#!/bin/bash
# judge36.sh NEW BASE BODYLESS OUTDIR -- one version on all of Track T's sets of cycle 36, about 35 minutes alone; OUTDIR/done says what has ended
N=$1; B=$2; H=$3; D=$4; mkdir -p $D; cd "$(dirname "$0")"
r(){ o=$1; shift; s=$(date +%s); "$@" > $D/$o.txt 2>&1; echo "$o $? $(( $(date +%s)-s ))s" >> $D/done; }
r leaves python3 leaves.py $N $B $H
r rest python3 rest.py $H $N
r ownfn python3 ownfn.py $H $N $B
r joined python3 joined.py $N $B $H
r chosen python3 chosenptr.py $N $B $H
r lentref python3 lentref.py $N $B
r twotag python3 twotag.py $N $B
r nevermade python3 nevermade.py $N $B
r elemcall python3 elemcall.py $N $B
r stale python3 stale.py $N $B $H
r again_u python3 again.py $N $B $H --via u
r rand1 python3 again.py $N $B $H --random 41000 3000
r rand2 python3 again.py $N $B $H --random 52000 3000
r cross python3 cross.py $N $B $H --every 8 --from 3
r loops python3 cross.py $N $B $H --loops --every 31 --from 3
r wrapped python3 cross.py $N $B $H --wrapped --every 31 --from 3
r overlap python3 overlap.py $N $B $H
r looplink python3 looplink.py $N $B $H --random 123000 5000
r armreturn python3 armreturn.py $N $B $H
r pairs python3 overlap.py $N $B $H --pairs 64000 4000
r advised python3 advised.py $N 64000 1500
r numbers python3 numbers.py $N 60000 1500
r again_f python3 again.py $N $B --via f,g,w,ug
r whole python3 ../cycle34-sets/whole.py run $N /tmp/t21/sets /tmp/t20/C $D/w.tsv
