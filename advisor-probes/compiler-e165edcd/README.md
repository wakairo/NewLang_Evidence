# Advisor probes at NewLang_Compiler main e165edcd (after cycle 29)

Evaluation of 2026-12-30 UTC. Baseline: main 4b8cfdd8. Release build, GCC 14.2, frontend only. The scripts hold absolute paths of the container. Not reviewed by Track F. `own` = `ptr` + `Allocation` + `LifetimeDomain`, `heap` = `HeapArray`. All rows: `results.txt`.

- **Public nine**: `m1`, `h06`, `h17` pass and run; `h07`, `m3`, `m4`, `h09`, `A2`, `B4` are refused as before. Confirmed. The `HeapArray` forms of the seven owner programs all pass.
- **New programs** (`new-programs`, written before seeing a result): of 22 valid ones (`a*`, `b*`), 18 pass with `HeapArray`. With `ptr`, 13 of those 18 pass and run without a leak under allocation failure (0 before). Refused: a Copy sum as the result (`a05`, `a06`), returning one of two (`a10`), one owner parameter with a local owner (`a11`). `b04`: see next. 8 wrong programs (`x*`) are all refused.
- **`--check` accepts, C17 refuses** (`nested-exits` `i1`, `i2`, `i5`; `new-programs` `b04`): an owner match inside an arm of an owner match inside a loop, where the inner arms leave the loop. `V1-BACKEND-UNSUPPORTED`, exit 4. Before, `--check` refused them. Without the loop (`i6`), or with a value from the inner match (`i3`), both entries pass.
- **One owner parameter is stricter than two** (`one-owner-shape`): `o1` and `o3` are refused with `CUSTODY-TERMINAL-MATCH`; the same function with an extra owner parameter (`o2`, `o4`) passes.
- **Number of owner parameters**: 2 to 6 pass (0.03 s), 7 is refused with `CUSTODY-CASE-LIMIT` (64 combinations).
- **Old inputs** (`tools/reg.py`): 3,302 files, 0 lost, 5 gained.
- **Random changes** (`tools/fz29.py`, seeds 29 and 30): 5,000 changes, 200 accepted and run with ASan + UBSan and failed allocations: no report, no leak. 8 more hit the C17 mismatch above, 23 lost `main`. 2 gave `P3-INTERNAL`; both use a keyword as a pattern name (`Some(fn)`, `Some(let)`), and one of them did so on the baseline too.
- **Four-times audit material** (`v2568/audit29/owner-audit-4x` at 53c369e3): `rig/verify.py` rerun with this compiler: 447 of 447 for each version shown. The change shown to the auditor is 6 to 23 changed lines in C and 18 to 38 in Pank, out of about 900 to 980.

## Added for the recommendations after cycle 29

- `facts/g*`: one array access under several grounds (`--check`): no guard refused; guard A, guard B, both, a transitive bound with a constant or with a variable, a bound from a function result, and a loop condition all pass. So the inputs for "several grounds" can be written today.
- `facts/z1_three_way_sum` (success, failure, no growth needed, as three variants) passes; `z2_BAD_three_way` (long index in the failure arm) is refused.
- **#2270, result after a join** (`tools/omit_*.patch`, `tools/reach.patch`, `tools/omit.py`): the arm number stored by `nl_h_owner_select` has no reader (`nl_h_owner_replay` is called once, with `NULL`, for the existence of the record). The state comparison is `owner_choice_frame` (each arm, then the replayed arm). Storing the opposite number, or removing the comparison for the arms, for the replay, or for both, changed the `--check` verdict of none of 2,251 inputs (39 of Track F, 712 compiler tests with a one-element allocation, 1,500 random changes; first diagnostic compared). The path was reached by 423 programs (392 random changes, 16 of Track F, 15 of all 3,024 compiler tests). In the unmodified logic the comparison itself refused one of them, and that one stays refused without it. `--check` only; C17 output was not compared here.
