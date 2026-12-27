# What the tools said (run by a script on exactly these files)

- P = the Pank compiler, without any contract. A program that it accepts has no undefined behaviour in its safe part: every bound, every arithmetic result, every conversion, every first write, every use of memory and every release is proved. `assert(P)` stops the program when P is false. There is no `unchecked` in these files.
- W = Frama-C 33.0 / WP on the C that the compiler writes. The `//@` lines of the program are its contracts; `annotate.py` copies them into the C (with the stubs of `stubs.h` for `calloc`, `free` and the copy). It proves every function against its contract, that no `assert` ever stops, that every loop ends, the bounds once more, and no unsigned wrap. Provers Alt-Ergo, Z3, CVC5; memory model Typed+Cast.
- B = CBMC on the C entry around `run`, for all addresses and lengths: it never refuses a call that the premises allow.
- T = the hidden tests with sanitizers, gcc -O2, clang -O2, failing allocations, small `cap`.

| | `0-shelf.nl` | `1-shelf.nl` (alpha) | `2-shelf.nl` (beta) |
| --- | --- | --- | --- |
| P | accepted | accepted | accepted |
| W | 877 of 877 goals | 1052 of 1052 | 1054 of 1054 |
| B | successful | successful | successful |
| T | 3003 cases pass | 3003 cases pass | 2950 cases pass |

Levels before the changes: G1 to G4 proved by P (G1 and G2 also by W); G5 proved by W and B; G6 tested only.

W proves the program against the contracts that are written in the file. It does not say whether those contracts mean what `REQUIREMENTS` and `GUARANTEES.md` say. In these files they say nothing about whether a tag is found or what is written (G6).
