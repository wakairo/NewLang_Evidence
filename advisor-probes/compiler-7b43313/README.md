# Advisor probes at NewLang_Compiler main 7b43313

Inputs used for the 2026-12-21 evaluation posted to NewLang_Compiler #2136.
Build: frontend-only Release (`-DNEWLANG_FRONTEND_ONLY=ON`), `newlangc --check`,
then `--emit-c17-to`, `gcc -std=c17 -O2`, native run. `results.txt` holds the
first stopping layer and diagnostic code per file; `SHA256SUMS` covers all files.

| Pair | Pass side | Stop side |
|---|---|---|
| Arm that does not write | `a3b_if_no_write.nl` (IF) | `a3c_match2_no_write.nl` (MATCH) |
| Whole-struct replace target | `a6d_struct_if.nl` (IF) | `a6b_struct_target_2arm.nl` (MATCH) |
| Array write loop | `b5c_direct_write_loop.nl` (direct loan) | `b5_write_array_helper_loop.nl` (helper) |

Arm-count controls that pass: `a1_five_two_ret.nl`, `a2_match_in_match.nl`.
Other stops: `a7_sum_target_if.nl` (sum target IF join), `b2_array_scan_helper.nl` (counter `c+1`).
