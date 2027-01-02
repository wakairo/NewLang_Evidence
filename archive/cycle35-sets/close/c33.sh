export PATH=/tmp/w/bin14:$PATH; N=$1; O=/tmp/s19/p0; D=$2; H=/home/user/NewLang_Evidence/archive/cycle33-sets; E=$H/results/a674fc06; mkdir -p $D; cd $H
(python3 rewrite.py $D/set >$D/rewrite.txt; python3 measure.py $N $D/set $D/rewrite.tsv; zcat $E/rewrite.tsv.gz >$D/base.tsv; python3 measure.py --report $D/rewrite.tsv $D/base.tsv >>$D/rewrite.txt; python3 types_run.py $N results/mtypes-used.py $D/types >$D/types.txt; python3 nested.py $N $D/nested 77123000 300 >$D/nested.txt)2>$D/e1 &
(python3 changed.py $D/changed >$D/changed.txt; python3 changed.py --measure $N $D/changed $D/changed.tsv; zcat $E/changed.tsv.gz >$D/changed-base.tsv; python3 changed.py --report $D/changed.tsv $D/changed-base.tsv >>$D/changed.txt; python3 late.py $N $O >$D/late.txt; python3 lines.py public $N /tmp/t33/f/public >$D/public.txt)2>$D/e2 &
(python3 carried.py $N $O --run >$D/carried.txt; python3 beside.py $N $O --run >$D/beside.txt)2>$D/e3 &
(python3 table.py $N >$D/table.txt; TAIL=1 python3 table.py $N $O >$D/table-tail.txt)2>$D/e4 &
wait; touch $D/done
