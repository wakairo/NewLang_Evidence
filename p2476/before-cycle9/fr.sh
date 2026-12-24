. /tmp/env.sh; f=$1; export NLF=$f; B=/tmp/m9s; S=/home/user/m9s; out=/tmp/w/fr_$f.txt; :>$out
for t in "two_heap two_heap two_heap_semantic" "handoff handoff live_tail_handoff" "five five five_root_three_field"; do set -- $t
 for v in /tmp/oldt $S; do python3 $v/tests/integration/$1_native_test.py $B/newlangc $B/$2_checked_probe gcc-14 $S/tests/fixtures/$3.nl none >/tmp/w/l_$f 2>&1; r=$?; echo "$([ $v = $S ] && echo now || echo old) $1 $([ $r = 0 ] && echo PASS || echo CAUGHT) $(grep -E 'Error|error' /tmp/w/l_$f | tail -1 | cut -c1-100)" >>$out; done; done
