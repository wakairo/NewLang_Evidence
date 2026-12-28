# judge.sh 名前 種：build.sh で組んだ候補を main と比べる一式（約6分。環境変数 BASE で main の組み立ての名前を変える）。時間を測る peak.py は別に、単独で流す
N=/tmp/c/$1; M=/tmp/c/${BASE:-main}; S=$2; E=/home/user/NewLang_Evidence; export NLMIX=/tmp/w/tmix M_=$M-b/newlangc
cd /tmp/w; for t in b u n always never; do ln -sfn $N-$t /tmp/w/J-${t:0:1}$([ $t = never ] && echo v); done; ln -sfn $N-never /tmp/w/J-v
M=$M_ python3 all4.py /tmp/w/J buna 0 1 | tail -4
M=$M_ python3 all4.py /tmp/w/J v 0 2 > J-v.txt; tail -1 J-v.txt; grep 違う J-v.txt | grep -v '^{' | awk '{print $NF}' | while read f; do $M_ --check $f >/dev/null 2>&1 || { $N-never/newlangc --check $f >/dev/null 2>&1 && echo "neverだけが通す $f"; }; done
M=/tmp/c/${BASE:-main}
for L in 15000 60000; do echo "上限$L"; python3 $E/f2606/heavy.py $((S*100000+L)) 1200 $M-l$L/newlangc $N-l$L/newlangc | tail -3; done; python3 $E/f2606/heavy.py $((S*100000)) 2000 $M_ $N-b/newlangc | tail -3
bash bat.sh $N-b/newlangc > J-bat.txt 2>&1; diff <(sed 's#/tmp/[^ ]*newlangc##' bat9.txt) <(sed 's#/tmp/[^ ]*newlangc##' J-bat.txt) && echo 固定の組は前と同じ
cd $E/f2596; python3 toldfuzz.py $N-b/newlangc 2500 $((S*100000+1)) $M_ | tail -2; python3 toldfuzz.py $N-never/newlangc 1500 $((S*100000+5001)) | tail -1; python3 samewords.py $((S*100000+9001)) 2500 $M_ $N-b/newlangc | tail -1; python3 notetrue.py $((S*100000+9001)) 2500 $M_ $N-b/newlangc | tail -4
cd ../f2609; python3 pairarg.py $N-b/newlangc 1500 $((S*100000+1)) $M_ | tail -1; cd ../f2591; timeout 200 python3 boolfuzz.py $N-b/newlangc 700 $((S*100000+1)) $M_ | tail -1
cd /tmp/w; python3 asan.py $N-a/newlangc; cd tmix; PATH=/tmp/w/ccbin:$PATH timeout 280 python3 mix.py $N-b/newlangc $((S+9000)) 400 $M_ --jobs 4 | grep -E "LOST|FALSE|NATIVE|programs"
