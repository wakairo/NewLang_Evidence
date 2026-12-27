# Step 2: change beta (4 byte sizes) on top of alpha

P = Pank compiler, W = Frama-C 33.0 / WP on the C from Pank (`proof/prove`, 1054 of 1054 goals), B = CBMC on the entry (`proof/entry`).

| | Level | Tool | Assumptions |
| --- | --- | --- | --- |
| G1 | proved | P (W for the bounds) | P1-P4, trust list |
| G2 | proved | P: no overflow or wrap. W: sizes and counts are <= 4294967295 where they are written as 4 bytes | the same |
| G3 | proved | P | the same |
| G4 | proved | P | the same |
| G5 | proved | W: 26 `assert`s never stop, all loops end; B: the entry never refuses | the same |
| G6 | tested | `./gate 2`, 593 cases; `proof/diff.c`, 400,000 random inputs with short tags; tags of 256,000 bytes by hand. W proves one part: `get4` gives the number that its 4 bytes mean | - |

Lower than the rest: none in G1 to G5. As in step 1, no tool proved that the lists have no ring; G5 does not need it, because `find` counts its steps and falls back to `scan`.

Smoke test of W: 29 of 163 places are unreachable, exactly the 26 `assert` stops and the 3 `default: abort()`; no other assumption was found contradictory (Alt-Ergo, 1 s a place).

Taken on trust (complete list):
- The Pank compiler, that its C means what the source means, and the C compiler; Frama-C, Alt-Ergo, CVC5, Z3, CBMC.
- `memmove` (contract `pf_copy`): writes only the target bytes, ends.
- `calloc` and `nl_try_heap_array` (contract `pf_try`): NULL, or fresh zeroed memory of the size, apart from `in`, `out`, `used` and the earlier allocation (P4).
- `free` (contract `pf_release`): ends. Use after release and double release are P's, not W's.
- `proof/annotate.py`: puts the contracts in the C, replaces those three calls, turns one-member unions into structs, drops the message before `abort`.
- WP's `Typed+Cast` memory model and its separation hypotheses; W does not check alignment.
- B: flat addresses, an object does not pass the last address, `used` is aligned.
- No `unchecked`, `assume` or axiom in the program.

What the change did:
- Broken: the contracts with the number 65535 (`placed`, `add_tag`, `drop_tag`), `get_size` and `put2` (gone), the counts `3 * items > n` and `3 * count <= i` in `read_all`.
- Came back without work: G1, G3, G4 (P accepted the code with its checks); the contracts and proofs of `hash`, `same`, `begins`, `put4`, `set_item`, `set_times`, `unlink`, `to_front`, `scan`, `find`, `run`; G5 of `write_all`.
- Needed work: `get4` with its contract; 65535 became 4294967295; 3 became 5 in `read_all` and in the table size of `run`; the offsets in `read_all` and `write_all`.
- By reasoning alone: G6 for the new layout (beyond the tests); time and memory stay proportional to m + b.
