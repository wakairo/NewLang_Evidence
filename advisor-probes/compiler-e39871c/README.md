# Advisor probes at NewLang_Compiler main e39871c

Inputs used for the 2026-12-22 evaluation after PRs #2426, #2427 and #2428.
Build: frontend-only Release. `run.sh COMPILER FILE` prints the first stopping
layer, or the native exit status (gcc C17, `-O2 -Wall -Wextra -Werror -pedantic`).
Allocation failure paths were not run.

- `results.txt`: these inputs at 7cc4d3f (before) and e39871c (after).
- `results-previous-inputs.txt`: the `compiler-7cc4d3f` inputs (Evidence commit
  5f52fca) at e39871c.

| Topic | Pass | Stop |
|---|---|---|
| Range of a value after IF, struct, sum or call | `g6` (re-asserted), `g9`, `z4` | `g1`-`g5`, `g7`, `g8`, `g10`, `g11`, `r_j*` |
| Loop state | `z2`, `q_k9` (scalar carry), `r_v1` (Array element) | `z1`, `r_c1`-`r_c3` (struct/sum carry), `q_k8`, `q_k11` (scalar written in place) |
| Loop writing one of two write Array refs | `q_d6` (last parameter) | `q_d5` (first parameter) |
| Allocation in a loop | `r_n1` (through a helper) | `r_n2` (direct) |

`q_s2` and `q_s5` are invalid programs and must be rejected.
Some inputs use syntax or conditions outside the selected source; see the diagnostics.
