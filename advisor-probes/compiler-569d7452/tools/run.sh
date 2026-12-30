# run.sh DIR : check, emit C, compile with sanitizers, run with alloc failures
D=$1; for f in $D/*.nl; do n=$(basename $f .nl); /tmp/b-new/newlangc --check $f >/tmp/p/o 2>&1; r=$?; /tmp/b-old/newlangc --check $f >/dev/null 2>&1; o=$?
s=""; if [ $r = 0 ]; then /tmp/b-new/newlangc --emit-c17-to /tmp/p/$n.c $f >/tmp/p/oc 2>&1 || s="C17-FAIL $(grep -o '\[[A-Z0-9-]*\]' /tmp/p/oc|head -1)"; if [ -z "$s" ]; then gcc-14 -std=c17 -O1 -fsanitize=address,undefined /tmp/p/$n.c /tmp/new/tests/p2507/trace.c -Wl,--wrap=malloc,--wrap=calloc,--wrap=free -o /tmp/p/$n.x 2>/tmp/p/cc || s="CC-FAIL"; for k in 0 1 2; do s="$s | $(P2507_FAIL=$k /tmp/p/$n.x 2>&1|tr '\n' ' '|cut -c1-70) rc=$?"; done; fi; else s=$(grep -m1 error /tmp/p/o | cut -d: -f2- | cut -c1-170); fi
echo "$n old=$o new=$r $s"; done
