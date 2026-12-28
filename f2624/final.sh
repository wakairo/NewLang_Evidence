export PATH=/tmp/w/ccbin:$PATH NLMIX=/tmp/w/tmix; C=/tmp/c; E=/home/user/NewLang_Evidence; O=/tmp/w/vf; T=$C/n2; B=$C/m5-b/newlangc; mkdir -p $O; cd $E
bd(){ local n=$1 s=$2 t=$3; shift 3; cmake -S $s -B $C/$n -G Ninja -DCMAKE_C_COMPILER=gcc-14 -DNEWLANG_FRONTEND_ONLY=ON -DBUILD_TESTING=OFF -DCMAKE_BUILD_TYPE=$t "$@" >/dev/null; ninja -j2 -C $C/$n newlangc | tail -1; }
A=-DNEWLANG_SUMMARY_ENTRIES=always
bd n2-b $T Release & bd n2-e $T Release $A & wait; bd n2-v $T Release -DNEWLANG_SUMMARY_ENTRIES=never & bd n2-a $T RelWithDebInfo $A -DNEWLANG_SANITIZER=address & wait
for L in 60000 15000; do rm -rf $C/n2s$L; mkdir $C/n2s$L; git -C $T archive HEAD | tar x -C $C/n2s$L; sed -i "s/ORDINARY_FUNCTION = 4000000/ORDINARY_FUNCTION = $L/" $C/n2s$L/src/semantic_check.c; bd n2-l$L $C/n2s$L Release & done; wait
rm -rf $C/n2t; mkdir $C/n2t; git -C $T archive HEAD | tar x -C $C/n2t; python3 - <<'P'
p='/tmp/c/n2t/src/main.c'; s=open(p).read()
s=s.replace("        if (result >= 0)\n            goto cleanup;\n        result = 1;",'        if (result >= 0) {\n            fprintf(stderr, "@TOLD %d\\n", result);\n            goto cleanup;\n        }\n        result = 1;').replace("        if (told >= 0)\n            result = told;",'        if (told >= 0) {\n            fprintf(stderr, "@TOLD %d\\n", told);\n            result = told;\n        }'); assert s.count('@TOLD')==2; open(p,'w').write(s)
P
bd n2t-e $C/n2t Release $A; echo built
for v in b e v; do K=$C/n2-$v/newlangc; echo "== $v"; python3 f2596w/widehand.py $K | tail -1; python3 f2596w/fieldwise.py $K | tail -1; python3 f2596/effects.py $K | tail -1; python3 $T/tests/p2596/effects.py $K wide | tail -1 | cut -c1-200; python3 f2596/toldhand.py $K | tail -1; python3 f2596/meet.py $K | tail -1; python3 f2622/hand.py $K $T | tail -1; python3 f2622/aside.py $K $T | tail -1; python3 f2624/botharms.py $K | tail -1; python3 f2624/handret.py $K | grep -c '!!!'; for t in unchecked places after_calls; do python3 -B $T/tests/p2557/$t.py $K gcc none 2>&1 | tail -1 | cut -c1-200; done; python3 $T/tests/p2567/order.py $K | tail -1; done > $O/hand.txt 2>&1
python3 f2622/widepromise.py $T $C/n2-b/newlangc $C/n2-e/newlangc $C/n2-v/newlangc >> $O/hand.txt 2>&1; python3 $T/tests/p2596/ways.py $C/n2-b/newlangc $C/n2-v/newlangc $C/n2-e/newlangc | tail -2 >> $O/hand.txt 2>&1
for v in b e; do for i in 0 1 2 3; do python3 f2620/runboth.py $B $C/n2-$v/newlangc $i 4 > $O/rb-$v$i.txt 2>&1; done; done
for i in 0 1 2 3; do python3 f2596w/bothways.py $B $C/n2-b/newlangc $i 4 > $O/bw$i.txt 2>&1; done
python3 /tmp/w/asan.py $C/n2-a/newlangc > $O/asan.txt 2>&1
for L in 15000 60000; do python3 f2606/heavy.py $((66200*100000+L)) 1200 $C/m5-l$L/newlangc $C/n2-l$L/newlangc | tail -3; done > $O/heavy.txt 2>&1
python3 f2622/linkfuzz.py $C/n2-e/newlangc 8833000 900 4 > $O/link.txt 2>&1
for v in b e; do python3 f2624/keptfuzz.py 8000000 1500 $C/n2-$v/newlangc | tail -2 | cut -c1-300; done > $O/kept.txt 2>&1
python3 f2624/ownret.py $C/n2-e/newlangc 8000000 600 | grep -E "^[0-9]+ (受理|!)" >> $O/kept.txt; python3 f2624/heapret.py $C/n2-e/newlangc 8000000 500 | grep -E "^[0-9]+ (受理|!)" >> $O/kept.txt
WIDE=1 LIMIT=40 timeout 1500 python3 f2620/bigrun.py $C/n2t-e/newlangc 250 8800000 > $O/big.txt 2>&1
echo done > $O/done
