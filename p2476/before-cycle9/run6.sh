. /tmp/env.sh; F=$1; T=$2; f=$3
/tmp/m9/newlangc $F/$f.nl >old_$f.c 2>/dev/null; o=$?; /tmp/m9s/newlangc $F/$f.nl >new_$f.c 2>/dev/null; n=$?
[ $o$n = 00 ] || { echo "$f GENFAIL $o $n"; exit; }
for cc in gcc-14 clang; do for opt in "-O0" "-O2" "-O1 -fsanitize=address,undefined"; do
 for v in old new; do $cc -std=c17 -fno-builtin $opt -Wl,--wrap=malloc,--wrap=free ${v}_$f.c $T -o ${v}_$f.x 2>${v}_$f.err || echo "$f $cc BUILDFAIL $v"; done
 for k in 0 1 2; do a=$(P2429_FAIL=$k ./old_$f.x 2>&1); ra=$?; b=$(P2429_FAIL=$k ./new_$f.x 2>&1); rb=$?; [ "$a$ra" = "$b$rb" ] && echo "ok $f [$b] rc=$rb" || echo "DIFF $f $cc $opt $k: [$a]$ra [$b]$rb"; done; done; done
