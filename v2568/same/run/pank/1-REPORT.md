# Step 1: change alpha (`find` moves a found tag to the front)

P = Pank compiler, W = Frama-C 33.0 / WP on the C from Pank (`proof/prove`, 1052 of 1052 goals), B = CBMC on the entry (`proof/entry`). Trust list as in step 0; nothing new.

| | Level | Tool | Assumptions |
| --- | --- | --- | --- |
| G1 | proved | P (W for the bounds) | P1-P4, trust list |
| G2 | proved | P, W | the same |
| G3 | proved | P | the same |
| G4 | proved | P | the same |
| G5 | proved | W: 28 `assert`s never stop, all loops end; B: the entry never refuses | the same |
| G6 | tested | `./gate 1`, 606 cases; `proof/diff.c`, 400,000 random inputs against a slow model | - |

Lower than the rest: none in G1 to G5.

How the loop in `find` ends: links may now go up, so the old reason (`next` is always an earlier tag) is gone. `find` counts its steps; after `count` steps it leaves the list and asks the new `scan`, which looks at every tag and gives the right answer without the lists. So W proves the end of the loop WITHOUT proving that the lists have no ring. That no ring arises, and so that `scan` is never needed, is argued: a tag is taken out of its place before it is put in front, so each live tag stays in one list once. In 400,000 random inputs `scan` was never called. If the argument were wrong, the cost is time, not a stop; an answer could be wrong only if a list also lost a tag (G6).

Taken on trust: the list of step 0. No `unchecked`, `assume` or axiom.

What the change did:
- Broken: G5 for `find` (falling measure), and the contract of `find`/`unlink` that rested on `next <= k`.
- Came back without work: G1 to G4 (P accepted the new code at once, with the usual `assert`s before each use); all contracts of `hash`, `same`, `begins`, `get_size`, `put2`, `put4`, `write_all`, `run`, `set_item`, and the texts of the contracts of `set_times`, `add_tag`, `drop_tag`, `read_all`.
- Needed work: `linked` weakened to `next <= count`; the step count and `scan` with its contract; `to_front` with its contract; new loop invariant and measure in `find`.
- New, proved by W: `find`, `unlink` and `to_front` leave `at`, `size` and `times` of every tag as they were (predicate `kept`), so also the order of the tags.
- By reasoning alone: every tag on the shelf can still be found afterwards; no ring; the average time.

No code outside `find` changed, except its helpers `unlink` (its contract only), `to_front` and `scan`, which only `find` uses.
