# Advisor probes at NewLang_Compiler main 8df83439

Inputs for the evaluation of cycle 20, 2026-12-28 UTC. Baseline: main 64ecc574. `sc` = 85f344d7 (PR #2606, summaries that decide, not merged).
Build: Release, Clang 18, frontend only. CTest was not run. Times are from a 4-core container with 2 to 4 checks at once, so read ratios, not seconds.

- **Track R's 40 of cycle 20** (52fa8842): `--check` accepts 38 -> 40, no wrong one of 40. Cycle 18: 32 -> 38. Cycle 19: 34 -> 40. The C was not built here.
- **Earlier inputs**: 7,689 different `.nl` from Evidence branches (`tools/collect.py`): accepted 5,010 -> 5,069, none lost (`results/regression.txt`).
  Three gained ones have BAD in the name. I read bad_prod2 (safe); the other two were read in the last evaluation (safe).
  `sc` accepts all 5,069.
- **One guard forgotten** (`tools/drafts.py`): 310 drafts made from the 120 originals by dropping one early exit or one side of a condition.
  187 are refused; none uses over 256 MB and twice the memory of the baseline. So #2613 is not common in nearly finished programs of a strong author.
- **#2613 reproduced**: 17 MB -> 3,914 MB (`memory/count4.nl`). Without the call of `row` the same counter is accepted (`v_no_call.nl`).
- **Random changes** (`tools/fuzz.py`, seeds 2020 and 2021, 85 s each, C run 1,500 times with GCC 14.2 ASan/UBSan/LSan): 701 accepted,
  no memory error or undefined behaviour; 55 did not end within 3 s, 6 stopped in a checked way. Four new bases use what cycle 20 added.
- **Where the wait comes from** (`waiting/`, cut from R's L1_inventory): `apply_all`, 17 lines, takes 0.1 s -> 5.7 s. The question is whether the line counter
  stays under the position, which the call of `apply_line` cannot change.

  | variant | main, seconds | bodies walked |
  | --- | ---: | ---: |
  | A as it is | 6.0 | 6,879 |
  | B without the call | 0.17 | 92 |
  | C the call in a helper that returns unit | 5.4 | not counted |
  | D without the relation of the counter | 0.13 | 88 |
  | F the call once, no loop | 0.08 | 69 |

  `sc` needs 11.6 s for A. The baseline also needs 5.5 s, and then refuses, so cycle 20 did not cause this.
- **`sc` on the heavy programs** (`results/heavy.jsonl`): L1 19.1 -> 27.0 s, cycle 19 L01 22.2 -> 29.6 s, N32 10.2 -> 17.5 s, cycle 18 L01 6.0 -> 5.7 s.
