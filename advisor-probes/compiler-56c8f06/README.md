# Advisor probes at NewLang_Compiler main 56c8f06

Inputs for the evaluation of cycle 15 (PR #2551), 2026-12-26 UTC. Baseline: main cafbdc70.
Build: Release, GCC 14.2, frontend only. CTest was not run. Paths in the generators point to the work folder.

- Earlier inputs (`generators/cmp.py`, 1,711 `.nl` of the fifteen earlier directories): accepted 1,170 -> 1,178, none lost,
  no generated C changed. The eight new ones return from a loop.
- `generators/fz1.py`: random changes of three programs that return sums and owners from loops, run 3,000 times each from C under
  ASan/UBSan/LSan with allocation failures. 3,600 tried, 300 accepted and run (16 of them did not end), 0 memory errors.
  Power: with the check for a lost owner at the end of a block switched off, 35 of 176 accepted are found unsafe.
- `generators/fz0.py` (the programs of cycle 14, new seed): 350 accepted and run, 0 memory errors.
- `inputs/limit_flip_from_F.nl`: Track F's example (Evidence b9ad519f). Reproduced: still accepted, in an arm that never runs.
- `inputs/main_i32.nl`: `fn main() -> i32` passes `--check`, and generation stops with V1-BACKEND-UNSUPPORTED, which does not
  name `main`. The spec wants `fn main() -> unit`; the refusal is right, the message is not.
- `results/inputs.txt`: verdicts of the small inputs. A struct cannot hold a `span`, a function cannot return one, and
  `export(c)` cannot take a span of a struct.
