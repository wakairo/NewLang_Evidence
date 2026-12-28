# Level 1 of `shelf.c`

`./prove-all` (about 1.5 minutes): every check is `ok`. `./gate 1`: PASS, 606 cases.

**Proved**
- L1a, L1b: Frama-C/WP (Alt-Ergo, CVC5, Z3), all functions, every input that P1 to P4 allow: 218 of 218 goals, with unsigned wrap and lost high bits checked too. The smoke tests found no contradiction in the contracts (68 of 68).
- L1d: CBMC on `run`, every `n` and `cap`, each allocation may fail; `read_all` and `write_all` are replaced by stubs. WP proves that these two leave the pointers `items` and `heads` alone; the call graph shows that only `run` allocates or releases.
- L1c: no tool was made to check every read. Reason: every local gets a value where it is declared, all heap memory comes from `calloc`, and `in` is written by P1. WP proves only that the bytes given to `memcmp` are initialized.

`prove-all` was tried on a copy with three planted bugs (index one too far, `HEAD - 1`, a missing `free`): it reports all three.

**On trust**
- P1, P2 (only `n`, `cap` at most 2^62; the limit on commands is not used), P3, and P4 as the one `admit` in `run`: size, separation, `heads` zeroed. CBMC checks size, zero, and that the two blocks are separate; that they are separate from `in`, `out`, `used` is P4 itself.
- Frama-C, CBMC, the provers, Frama-C's contracts for `memcmp` and `memcpy`, and WP's typed memory model (`Typed+Cast`: it accepts the `uint8_t*` to `char*` casts at these two calls).
- Not counted: termination, `memcmp`'s `danglingness` (WP does not know it; the input bytes are no pointers), pointer alignment (off).
- Three checks are taken out in `prove-all` by their exact text, because the loss is wanted: the hash (2) and the low byte in `put` (1). `shelf.c` has a comment at both places. If one of these expressions is changed, the check shows as open.

**Changes of the C code**
1. `run`: `malloc(most * sizeof *s.items)` is now `calloc(most, sizeof *s.items)`. A real break of L1b: the product wraps from about n = 1.73 * 10^18, which P2 allows. No bad access followed from it in practice, because the second allocation is then 2^62 bytes and fails.
2. `get`: `v << 8 | p[i]` is now `v * 256 + p[i]`, the same value. The provers could not bound the shift.
3. `slot_of`, `put`: only line breaks and the two "wanted" comments.

**Annotations**: contracts for all functions, three ghost variables (the input, and the number of `A` commands). The `assert`s in `find` and `add` are only steps for the provers. I tried to leave out some of them and the proof then failed; I did not try each one alone, so the set is small but not shown to be the smallest.

**Open**: nothing in L1a, L1b, L1d. L1c rests on the reason above, not on a tool.
