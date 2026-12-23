# Advisor probes at NewLang_Compiler main edda6c4c

Inputs for the 2026-12-23 (JST) evaluation after PR #2452. Baseline: main 6eb45536.
Build: frontend-only Release, GCC 14.2.0. `run.sh COMPILER FILE` prints the first
stopping layer, or the native exit status with -O2 and with ASan/UBSan.
Allocation failure was NOT injected; CTest was not run.

- `l`, `m`, `k`, `x`: allocations in and around loops (body shape, state before the
  loop, arms and refs, and a 13 x 5 x 5 product). 424 of 426 are native; 33 before.
  The other two (`m/11_*`) put a loop in a Domain loan (ALLOCATED-DOMAIN-LOAN).
- `q2`, `s2`: loop parameters and values that live before the loop.
- `n`: 12 unsafe loop bodies and `00_ok`, their valid twin. All 12 are rejected.
- `b`, `v/d*`: declarations of self-referential structs. Only "link first, then
  one u8" is accepted.
- `v/s*`, `v/swap1.nl`: `swap` of two locals passes CHECK and stops in C17.
- `h`, `v/ptrarg.nl`: helpers that take a node, a ref or a ptr.
- `results-previous-inputs.txt`: the 211 inputs of the four earlier directories.

No input of this directory reaches P14-LOOP-STATE at edda6c4c. In the source, that
diagnostic is given only if `nl_loop_header_create_bounded` fails at the loop entry
(`semantic_check.c`, `loop.unrepeated`), so its cause is in the state before the loop
or in the initial values of the loop parameters, not in the loop body.

`generators/` has absolute paths of the session that ran them.
