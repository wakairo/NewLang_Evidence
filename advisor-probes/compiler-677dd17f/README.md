# Advisor probes at NewLang_Compiler main 677dd17f (after cycle 30)

Evaluation of 2026-12-30 UTC. Baseline: main e165edcd. Release build, GCC 14, frontend only. The scripts hold absolute paths of the container. Not reviewed by Track F. `own` = `ptr` + `Allocation` + `LifetimeDomain`, `heap` = `HeapArray`. All rows: `results.txt`.

- **Earlier findings**: `o1`, `o3`, `a05`, `a06`, `a10`, `a11`, `i1`, `i2`, `i5`, `b04` of compiler-e165edcd now pass and run.
- **Lengths** (`lengths`): 14 new valid programs refused before all pass and run (other arm, `&&`, renamed flag, two growths, relay, capacity as a number, a loop up to the capacity, a wanted length known only at run time, no function, a `u8` code as the flag). 5 wrong ones are refused. `g11` is not valid (a sum inside a struct).
- **Owners** (`new-programs`, written before seeing a result): 19 valid; 18 pass with `heap`. Of those 18, `own` passes 10 (1 before). 6 wrong ones are refused in both forms.
- **`--check` accepts, C17 refuses** (`choose-one/own/n1`, `n2`): two owners are opened, an `if` picks one and closes the other, the result is bound with `let`, then closed. `--check` 0, `--emit-c17-to` 3 with `P13-JOIN-PRECISION`. The baseline does the same, so it is not new in cycle 30. With the `if` in a helper (`n4`) both entries pass. My reading of the spec: §18.1e and §34.2 cover it; Track M has not ruled.
- **Refused by `--check`, pass with `heap`**: `n3` (open two and return the chosen one), `v1` (two parameters, choose, close), `c02` and `v4` (nested `if`, `CONTROL-PATH-LIMIT`), `v5` (`p && q` as the condition), `d05` and `v8` (inside a match arm, keep or close the same owner). `c03` (choice by `return`) and `c07` (choice by `match`) are Deferred by §18.1e. `e01`, `d06`, `d07` need a ruling.
- **Old inputs** (`tools/reg.py`): 5,321 files, 0 lost, 19 gained.
- **Random changes** (`tools/fz30.py`, seeds 301 and 302): 5,000 changes, 492 accepted and run with ASan + UBSan and failed allocations: no report, no leak. 15 lost `main`. 1 gave `P3-INTERNAL` (a keyword as a pattern name, known).
