# Advisor probes at NewLang_Compiler main 7cc4d3f

Inputs used for the 2026-12-22 evaluation after PR #2418 (NewLang_Compiler #2136, #2394).
Build: frontend-only Release, `newlangc --check`, then `--emit-c17-to`,
`gcc -std=c17 -O2 -Wall -Wextra -Werror -pedantic`, native run (all allocations succeed).
`results.txt` lists the first stopping layer at 7b43313 (before) and 7cc4d3f (after).

| Topic | Pass | Stop |
|---|---|---|
| Allocation in a sum MATCH arm | `m06` (by value) | `q1`, `t3`, `t4`, `t5` (borrowed) |
| Same, with Return in an allocation arm | `m06`, `q2v` (by value) | `m05`, `q2` (borrowed) |
| Helper that writes in one IF arm only | `m04`, `q5` (local or field ref) | `m02`, `m03`, `q4` (payload ref) |
| Allocation, then write through a caller's ref | | `n10`, `m08`, `q8` |

`replay-budget-experiment.diff` is an experiment, not a proposed patch. With it,
`q1`, `t3`, `t4` and `t5` reach native; `m05` and `q2` still stop.
`x*` and `y*` are invalid programs and must be rejected.
