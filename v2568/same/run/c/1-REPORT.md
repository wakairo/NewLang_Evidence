# Step 1: change alpha (`find` moves the tag to the front)

`./gate 1` passes. WP as in step 0, up to 25 s per goal; CBMC `tmp/cb`.
At the end of the step every goal had been proved at least once, except the 7 about `calloc`/`free` that CBMC checks. That is put together from a complete run (561 of 571; open: those 7 and 3 assertions in `step`) and later runs of the changed parts only (all lemmas 45/45, `step` 70/70).

| | Level | Tool | Under which assumptions |
| --- | --- | --- | --- |
| G1 | proved | WP; CBMC for the allocations | P1-P4 |
| G2 | proved | WP, unsigned wrap checked too | P1-P4 |
| G3 | argued | - | as in step 0: `calloc`, initializers, P1; no tool for every input |
| G4 | proved | CBMC on `run`, every n and cap up to 2^62, every pattern of failing allocations | `read_all`, `write_all` stubbed; they do not allocate or free (read in the source) |
| G5 | proved | WP: a variant for every loop | P1-P4 |
| G6 | proved | WP: contract of `run` | P1-P4, with at most 100,000 commands |

Lower places:
- G3 as a whole: argued.
- G6, answer 3: argued, the contract of `run` does not say when 3 is returned.
- The average time is argued, not proved.

Taken on trust: the same list as in step 0 (`admit P4` in `run`; contracts of `new_items`, `new_heads`, checked by CBMC up to its object size; CBMC's `calloc`/`free`; WP's memory model, Qed and provers; P1, P2). New: ghost code (`rank`, `clock`, labels) does not change the program; Frama-C checks that.

What the change broke: G1, G2, G5, G6. The old invariant "links go to smaller item numbers" is no longer true; it gave the end of the loop in `find` and "no tag is jumped over".

- Came back without work: G4 (`run` did not change; CBMC run again). In WP: `hash_lemma`, `get`, `put`, `copy`, `slot_of`, `equal`, `run`.
- Needed work: a ghost rank per item (when it last came to the front) and a ghost clock; the chain predicates now speak of ranks; lemmas over two moments (`still_*`, `linked_*`, `move_*`, `one_link`, `not_to_a`, `more_*`, `counts_all`). New contract and assertions in `find`; changed annotations in `link`, `unlink`, `more`, `fill`, `step`, `read_all`.
- `write_all` was not broken; its open assertion from step 0 is now proved (`outputs_stay`). The two open assertions in `unlink` are gone: `find` now returns the tag at the front, so that branch is never taken, and the contract of `unlink` says so.
- By reasoning alone: G3.

Deviations from the text of the change:
- the parameters `items` and `heads` of `find` lost their `const`, because `find` now writes links. No call changed.
- there are no taken-away tags to unlink on the way: `unlink` already takes them out at once.
- outside `find`, only comments, contracts and ghost code changed.
