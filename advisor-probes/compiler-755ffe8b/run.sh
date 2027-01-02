# usage: run.sh file : build generated C with ASan/UBSan, run with no failure and alloc 1..6 failing
f=$1; t=$(mktemp -d); /tmp/b-755ffe8b/newlangc --emit-c17-to $t/o.c "$f" 2>/dev/null || { echo "$f NOC"; exit; }
gcc-14 -std=c17 -O1 -g -fsanitize=address,undefined -fno-sanitize-recover=all -Wl,--wrap=malloc,--wrap=calloc,--wrap=aligned_alloc $t/o.c /tmp/fail.c -o $t/x 2>$t/cc || { echo "$f CCFAIL $(grep -m1 error $t/cc)"; exit; }
r=""; for i in 0 1 2 3 4 5 6; do FAIL_AT=$i timeout 10 $t/x >$t/out 2>&1; c=$?; r="$r $c"; [ $c -ne 0 ] && r="$r($(grep -m1 -oE 'ERROR: [A-Za-z]+: [a-z-]+|runtime error.*|[Aa]ssert.*' $t/out | head -c 90))"; done
echo "$f$r"; rm -r $t
