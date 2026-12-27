# Step 0: the program as it was

Tools: P = Pank compiler (`./check`), checks in the program left on. W = Frama-C 33.0 / WP (Alt-Ergo, CVC5, Z3) on the C that Pank writes (`proof/prove`; contracts are the `//@` lines of `shelf.nl`): 877 of 877 goals. B = CBMC on the C entry `run` (`proof/entry`), loop-free, all addresses and lengths.

| | Level | Tool | Assumptions |
| --- | --- | --- | --- |
| G1 | proved | P (W again, for the bounds) | P1-P4, trust list |
| G2 | proved | P: no overflow or wrap. W: sizes <= 65535 and counts < 2^32 before they are written as 2 and 4 bytes | the same |
| G3 | proved | P (memory from `calloc` is 0) | the same |
| G4 | proved | P | the same; `free` releases |
| G5 | proved | W: all 24 `assert`s and the `default: abort()` never stop, every loop has a falling measure. B: the entry never refuses | the same |
| G6 | tested | `./gate 1`, 606 cases | - |

Lower than the rest: none in G1 to G5. (Stack use is not covered by any tool; there is no recursion and frames are small.)

Taken on trust:
- The Pank compiler, that its C means what the source means, and the C compiler; Frama-C, the provers, CBMC.
- `memmove` (contract `pf_copy`): writes only the target bytes, ends.
- `calloc` and `nl_try_heap_array` (contract `pf_try`): NULL, or fresh zeroed memory of the size, apart from `in`, `out`, `used` and the earlier allocation (P4).
- `free` (contract `pf_release`): ends. W does not model the release; use after release and double release are P's.
- `proof/annotate.py`: puts contracts in the C, replaces the three calls above, turns one-member unions into structs, drops the message before `abort`. The entry is cut and checked separately by B.
- WP's `Typed+Cast` memory model and its separation hypotheses (globals apart from arguments); alignment is not checked by W.
- B: flat addresses, an object does not pass the last address, `used` is aligned.
- No `assume`, axiom or `unchecked` in the program.

Changes to the program: `find` takes `count` (for the contract only), `set_item` and `unlink` are cut out of `find`/`add_tag`; same behaviour and time.
A smoke test of W (are the assumptions contradictory?) did not finish in 6.5 minutes; what it reported by then were only `abort` calls being dead, as wanted.
