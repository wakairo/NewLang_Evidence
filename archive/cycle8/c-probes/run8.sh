N=$1; f=$2; b=$(basename $f .nl); d=$(mktemp -d); trap "rm -rf $d" EXIT
s=$(date +%s%N); o=$(timeout 60 $N --check $f 2>&1); r=$?; ms=$(( ($(date +%s%N)-s)/1000000 ))
if [ $r != 0 ]; then echo "$b | CHECK$r $(echo "$o"|grep -m1 error|sed 's/^[^:]*:\([0-9:-]*\): error/\1/'|cut -c1-75) | ${ms}ms"; exit; fi
$N --emit-c17-to $d/o.c $f >$d/l 2>&1 || $N --emit-c17-to $f $d/o.c >$d/l2 2>&1 || { echo "$b | C17 $(head -1 $d/l|cut -c1-110)"; exit; }
gcc-14 -std=c17 -O2 -Wall -Wextra -Werror -pedantic $d/o.c -o $d/x 2>$d/e || { echo "$b | GCC $(head -2 $d/e)"; exit; }
gcc-14 -std=c17 -O1 -fsanitize=address,undefined -fno-sanitize-recover $d/o.c -o $d/y 2>$d/e || { echo "$b | GCCSAN"; exit; }
timeout 10 $d/x >/dev/null 2>&1; a=$?; timeout 20 $d/y >/dev/null 2>&1; echo "$b | native $a san $? | ${ms}ms"
