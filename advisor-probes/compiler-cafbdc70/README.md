# Advisor probes at NewLang_Compiler main cafbdc70

Inputs for the evaluation of cycle 14 (PR #2541), 2026-12-26 UTC. Baseline: main 926f45df.
Build: Release, GCC 14.2, frontend only. CTest was not run. Paths in the generators point to the work folder.

- Earlier inputs (`generators/cmp.py`, 1,692 `.nl` of the fourteen earlier directories): accepted 1,169 -> 1,170, none lost,
  no generated C changed.
- `generators/fz.py`: random changes of four programs that call C and carry owners in sums. Accepted ones are called 3,000 times
  each from C under ASan/UBSan/LSan, with allocation failures and a C side that writes random values.
  Accepted and run: 1,352 without a memory error, 15 stopped by the overlap check. `results/mutation.txt`.
  Power: 33 of 630 accepted are found unsafe when the checker does not forget what C wrote, 92 of 522 when it does not refuse a lost owner.
- `inputs/opaque_unused_BAD_C.nl`: DEFECT. CHECK and generation succeed, and the C does not compile (`unknown type name nl_type_N`),
  when a function takes a `ref` to a type of C and no function with such a parameter reaches a call of C. Not a safety problem.
- `results/one-operator.txt`: `a + b + c`, `a * b + c`, `a + b < c` and `(a + b) + c` are refused for usize, u32 and i32; `{ a + b } + c` is accepted.
  This is the rule of the spec (section 7.4: no general grouping parentheses), not a defect.
- `results/functions.txt`: 18 small functions. B_*: ways to write the change of item B of v2536/plan. `s > 0 && usize(s) < m` as the
  condition is refused, the same with a nested `if` is accepted.
- Yardstick of v2536/promises on zlib 1.3.1 (`sites.py`): see the counts for gzclose, gzclose_r and gzclose_w in `results/sites-gzclose.txt`.
