# Advisor probes at NewLang_Compiler main e1cfa160 (during cycle 32, after #2658 / #2659 / #2660)

Evaluation of 2027-01-01 JST. Baseline: e3295614 (tag `compiler-minus-0.7`). Release build, GCC 14, frontend only. Not reviewed by Track F, no ruling by Track M. `own` = `ptr` + `Allocation` + `LifetimeDomain`, `heap` = `HeapArray`.

In the result files each line is `program old(--check/--emit-c17-to) new(--check/--emit-c17-to) diagnostics`. `nw` = `runtime-choice-then-use`, `nk` = `known-choice-then-use`.

- **Old probes of compiler-e3295614, rerun** (`old-probes-rerun.txt`, 194 sources): 0 lost. Of the 14 `own` programs with a run-time condition, 11 now pass (the 2 `export_*` ones were checked with `--emit-c-library`). The 3 `*_helper_tail` (a function returns the chosen owner) are still refused. Of the six spellings, `p0` and `p5` pass, `p1`-`p4` are refused.
- **New: run-time choice, then something before the close** (`runtime-choice-then-use`): 9 valid programs `v0`-`v8`. `heap` 9, `own` 1. Only `v0` (the close follows the choice at once) passes. Putting `let m = u8(1);`, an assert, a call, or a rename `let q = k;` in between is refused with `P13-JOIN-PRECISION`. The 4 wrong programs are refused.
- **Same programs with the condition `true`** (`known-choice-then-use`): `own` passes all 9. So the result still depends on whether the condition is known and on the next statement.
- **Runs** (`newly-accepted-runs.txt`): 33 newly accepted `own` programs, normal and with the 1st to 4th allocation failing, ASan + UBSan: 165 runs, no report, no leak.
- **Compiler corpus**: a random 1,200 of the 3,037 `.nl` files in `tests` and `examples`: same exit codes on both mains.
