B=/tmp/f-$1; C=$B/newlangc; G="$2"; S=${3:-none}; P=/tmp/f-cand; cd /home/user/p2476; R=$PWD; GG=/tmp/guard-$1
r(){ n=$1; shift; o=/tmp/o-$n-$$.log; s=$(date +%s); "$@" >$o 2>&1; c=$?; echo "$n rc=$c $(( $(date +%s)-s ))s"; [ $c = 0 ] || tail -2 $o | cut -c1-900; rm $o; }
r p1412 python3 -B tests/p1412/native_ci.py $C $G $S
r p1387s python3 -B tests/p1387/cli.py $GG tests/p1387 $G $S
r p1393s python3 -B tests/p1393/cli.py $GG tests/p1393 $G $S
r five python3 -B tests/integration/five_root_source_test.py $GG $P/captured_closure_test $G $S
r owner python3 -B tests/integration/typed_owner_test.py $C tests/fixtures/live_tail_handoff.nl $P/typed_owner_test $G $S
F=tests/fixtures; I=tests/integration
r two python3 -B $I/two_heap_native_test.py $C $P/two_heap_checked_probe $G $F/two_heap_semantic.nl $S
r alloc python3 -B $I/allocated_native_test.py $C $P/allocated_checked_probe $G $F/allocated_node_semantic.nl $S
r hand python3 -B $I/handoff_native_test.py $C $P/handoff_checked_probe $G $F/live_tail_handoff.nl $S
r fiven python3 -B $I/five_native_test.py $C $P/five_checked_probe $G $F/five_root_three_field.nl $S
r p1387n python3 -B tests/p1387/native.py $C $P/five_checked_probe tests/p1387 $G $S
r p1393n python3 -B tests/p1393/native.py $C $P/p1393_probe tests/p1393 $G $S
r p1393r python3 -B tests/p1393/native.py $C $P/p1393_probe tests/p1393 $G $S --retained-live
