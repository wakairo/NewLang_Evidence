# compilerbuild cc san
B=/tmp/f-$1; C=$B/newlangc; G="$2"; S=${3:-none}; P=/tmp/f-cand; cd /home/user/p2476; R=$PWD
GG=/tmp/guard-$1; printf '#!/bin/sh\nexec python3 -B /home/user/p2476/tests/p2443/before_guard.py %s "$@"\n' $C > $GG; chmod +x $GG
r(){ n=$1; shift; "$@" >/tmp/o-$1-$n.log 2>&1; c=$?; echo "$n $1 rc=$c $([ $c = 0 ] || tail -2 /tmp/o-$1-$n.log | cut -c1-700)"; }
r(){ n=$1; shift; o=/tmp/o-$n-$$.log; "$@" >$o 2>&1; c=$?; echo "$n rc=$c"; [ $c = 0 ] || tail -2 $o | cut -c1-900; rm $o; }
r init python3 -B tests/integration/node_initial_test.py $C $P/node_initial_test $G tests/fixtures $S
r p490 python3 -B tests/p490/frontier_test.py $C $P/p490_public_probe $P/p471_public_probe $P/node_join_native_probe $G $R $S
r p572 python3 -B tests/p2397/legacy_loan_current.py p572 $C $P/p572_public_probe $P/p534_semantic_gate $G tests/p572 $S
r p626 python3 -B tests/p626/native_test.py $GG $P/p626_public_probe $P/p508_gate_test $P/p626_comparison_gate $G tests/p626 $S
r p628 python3 -B tests/p2397/legacy_loan_current.py p628 $GG $P/p628_public_probe $P/p517_gate_test $P/p626_comparison_gate $P/p534_semantic_gate $G tests/p628 $S
