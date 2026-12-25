# Advisor probes at NewLang_Compiler main 4be6b586

Inputs for the 2026-12-25 evaluation of cycle 11 (PR #2512, #2511). Baseline: main 077e340f.
Build: frontend-only Release, GCC 14.2.0. Generated C was run with -O2 and with ASan/UBSan. CTest was not run.
`_ok` is valid and `_BAD` is invalid by the evaluator's reading. Paths in the generators point to the original work folder.

- `results/previous-inputs-1549.txt`: inputs of the eleven earlier directories. Accepted 1,114 -> 1,114, none lost, none of 252 `_BAD` accepted.
- `heap`: 25 ordinary programs that allocate a buffer of run-time length. 18 accepted, 0 of 34 `_BAD` accepted.
  Refused: a growing vector carried by a loop, a nested loop, `Option<struct with HeapArray>`, an `Option<HeapArray>` field,
  `return Option::Some(i)` inside a loop, one join of `Option`, and `w * h` elements filled without a check per element.
- `heap-extra`: smallest forms and rewrites. `push5_straight_ok` grows a vector five times in a row and is accepted; `ref_grow_ok` needs `replace`.
  `break_opt` and `break_idx` are accepted rewrites of the refused search that returns an `Option` from a loop.
- `generators/mut.py NEWLANGC SEED SECONDS OUT DIRS`: changes accepted heap programs at random and runs what is still accepted under
  ASan/UBSan. Seeds 11 and 12: 2,184 accepted programs ended in time, none unsafe. The run stops after a time limit, so counts vary by machine.
  Its power is low: on 65ac4ce0, which has a known leak (#2508), seed 11 finds nothing.
- `c17-stop`: accepted by CHECK, then stopped by the C17 generator (`V1-BACKEND-UNSUPPORTED`).
- The value-pilot cores (`core-swap/cases` at e4dc1dd9) give the published verdicts on this main; 75, 87 and 139 no longer need a draft.
