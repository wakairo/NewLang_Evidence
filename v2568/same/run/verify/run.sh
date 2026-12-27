#!/bin/bash
# 作者と別に、6つの版をWPとCBMCで流し直す
eval $(opam env --switch=fc 2>/dev/null); cd /home/user/same19/verify
c() { for v in 0 1 2; do mkdir -p c$v/tmp; cp ../c/out/$v-shelf.c c$v/shelf.c; cp ../c/run.h c$v; cp ../c/tmp/g4.c c$v/tmp; (cd c$v
 A="-machdep gcc_x86_64 -cpp-extra-args=-I. -wp -wp-rte -warn-unsigned-overflow -wp-prover alt-ergo,z3,cvc5 -wp-par 2 -wp-timeout 25"
 [ $v = 2 ] && A="$A -wp-split"
 timeout 3000 frama-c $A shelf.c > wp.log 2>&1
 C="--malloc-may-fail --malloc-fail-null --memory-leak-check --pointer-check --bounds-check --signed-overflow-check --unsigned-overflow-check --conversion-check --object-bits 6"
 goto-cc -I. --function main_run tmp/g4.c -o a.gb && goto-instrument --remove-function-body read_all --remove-function-body write_all a.gb b.gb >/dev/null && cbmc $C b.gb > cb1.log 2>&1
 goto-cc -I. --function main_new tmp/g4.c -o c.gb && cbmc $C --z3 c.gb > cb2.log 2>&1); done; echo done > c.done; }
p() { for v in 0 1 2; do mkdir -p p$v; cp ../pank/out/$v-shelf.nl p$v/shelf.nl; cp ../pank/run.h ../pank/proof/* p$v; (cd p$v
 /tmp/pank-m19 --emit-c-library port shelf.nl > check.log 2>&1; echo "exit $?" >> check.log
 python3 annotate.py shelf.nl port.c annotated.c > ann.log 2>&1
 timeout 3000 frama-c -machdep gcc_x86_64 -cpp-extra-args="-I." -wp -wp-rte -warn-unsigned-overflow -wp-model Typed+Cast -wp-prover alt-ergo,z3,cvc5 -wp-par 2 -wp-split -wp-timeout 20 annotated.c > wp.log 2>&1); done; echo done > p.done; }
c & p & wait
