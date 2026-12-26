f=$1; k=$(echo $f|tr / _); cd /tmp/w22
timeout 20 /tmp/b22/newlangc $f > /tmp/c15/flipo/$k.c 2>/tmp/c15/flipo/$k.e; rc=$?
[ $rc = 0 ] || { echo "$f emit=$rc"; exit; }
gcc-14 -std=c17 -O1 -fsanitize=address,undefined -fno-sanitize-recover /tmp/c15/flipo/$k.c -o /tmp/c15/flipo/$k.x 2>/dev/null || { echo "$f CFAIL"; exit; }
timeout 5 /tmp/c15/flipo/$k.x >/dev/null 2>&1; echo "$f run=$?"
