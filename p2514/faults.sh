cd /home/user/w/t12/archive/cycle12-entry
for f in 1 2 2wrap 2one 3 3end 4 4touch 4empty 5 5empty null; do
 FAULT=$f python3 -B /home/user/NewLang_Compiler/tests/p2514/run.py /home/user/w/fakecc gcc-14 none >/dev/null 2>&1; a=$?
 python3 run_entry.py --make "/home/user/NewLang_Evidence/p2514/mklib.sh /home/user/w/b/newlangc {src} {c} {h} $f" entry-public.jsonl /tmp/ft.$f > /tmp/fo.$f 2>&1
 echo "$f own=$a T: $(grep 'did not do' /tmp/fo.$f | cut -c1-200)"
done
