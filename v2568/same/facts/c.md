# What the tools said (run by a script on exactly these files)

- W = Frama-C 33.0 / WP: every function against its ACSL contract, with the checks for run-time errors (bounds, division, signed overflow) and also for unsigned wrap (`-warn-unsigned-overflow`). Provers Alt-Ergo, Z3, CVC5; memory model Typed.
- B = CBMC on `run`, with `read_all` and `write_all` replaced by bodies that return anything, for every `n` and `cap` up to 2^62 and every pattern of failing allocations: pointer checks, double free, leaks; and on `new_items`, `new_heads`: the contracts that W takes for them, for every size.
- T = the hidden tests with sanitizers, gcc -O2, clang -O2, failing allocations, small `cap`.

| | `0-shelf.c` | `1-shelf.c` (alpha) | `2-shelf.c` (beta) |
| --- | --- | --- | --- |
| W | 498 of 507 goals | 569 of 576 | 834 of 849 (goals split finer) |
| goals of W left open | 7 about `calloc`/`free`; 1 assertion in `unlink`; 1 in `write_all` | 7 about `calloc`/`free` | 15 parts of those 7 |
| B | successful | successful | successful |
| T | 3003 cases pass | 3003 cases pass | 2950 cases pass |

Levels before the changes: G1, G2, G5, G6 proved by W, apart from what rests on the 2 open assertions (argued); G4 proved by B; G3 argued (both arrays come from `calloc`, every local has an initializer).

W proves the program against the contracts that are written in the file. It does not say whether those contracts mean what `REQUIREMENTS` and `GUARANTEES.md` say. No check for contradictory assumptions was run. `admit` in `run` is an assumption, not a proof.
