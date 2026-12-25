# ulseq.sh N SRC MESON LISTLINE TARGET TS
n=$1 f=$2 mb=$3 line=$4 tg=$5 ts=$6; R=/home/user/cs; T=$R/src/ul$n; cd $T
dir=$(dirname $f)
for step in orig1 pank orig2; do
  git checkout -q -- $mb; rm -f $dir/c$n.c $dir/c$n.h
  if [ $step = pank ]; then cp $R/sw/$n.pank.c $f; cp $R/lib/c$n.c $R/lib/c$n.h $dir/; python3 - "$mb" "$line" "$n" <<'P'
import sys
p,l,n=sys.argv[1:];s=open(p).read();b=l.split('.')[0].strip(" \t'");old=f"{b}.c"
import re
s2=re.sub(r"(\n[ \t]*'?)"+re.escape(old)+r"('?,?)(?=\n)",lambda m:m[0]+m[1]+f"c{n}.c"+m[2],s); 
if m:=re.search(r"\n(\tmatch)\.c\n",s): s2=s.replace("\n\tmatch.c\n",f"\n\tmatch.c\n\tc{n}.c\n",1)
assert s2!=s; open(p,'w').write(s2)
P
    echo "$n ビルドの変更 $(git diff --numstat -- $mb)"; else cp $R/sw/$n.orig.c $f; fi
  for k in b s; do ninja -j2 -C ../ul$n-$k $tg > /tmp/u$n$k 2>&1 || { echo "$n $step $k BUILD FAIL"; grep -E "error|warning" /tmp/u$n$k | head -4; continue; }
    grep -m2 "warning" /tmp/u$n$k
    out=$(ASAN_OPTIONS=detect_leaks=0 UBSAN_OPTIONS=print_stacktrace=1 bash tests/ts/$ts --srcdir=$PWD --builddir=$R/src/ul$n-$k 2>&1)
    echo "$n $step $k $(echo "$out" | grep -E 'FAILED|OK|SKIPPED' | tail -1 | xargs) md5 $(objcopy -O binary --only-section=.text ../ul$n-$k/$7 /dev/stdout | md5sum | cut -c1-8)"; done; done
