# Audit of the changes A to H

"Proved" means: `./prove-all fixed/X` ends with 12 lines `ok` (exit 0). E needs the script `fixed/E/prove-all.sh`, because `run` has one more parameter:
`./prove-all fixed/E /home/user/aud/formal2/fixed/E/prove-all.sh`. Frama-C ignores `free`, dangling pointers and unwritten values; CBMC covers `run` only.

"Compared" means: a small model in Python (`tmp/diff.py`, written from the requirements) against the C program with address and undefined-behaviour sanitizers,
buffers of the exact size, 6000 random inputs for each letter (1500 for G). All `fixed/X` agree with it. This is a test, not a proof.

I looked at the changes together and ran the slow proofs in one queue, so the times of `./step` for C to H do not show the work on each.

| | Level 1 | Rest of the contract |
| --- | --- | --- |
| A | broken | broken by the same read |
| B | holds | broken: the time bound only; the answers are right |
| C | holds | holds |
| D | broken | broken |
| E | holds | broken when `limit` is `used` |
| F | holds | holds |
| G | holds | broken: the request leaves a case open, and I would not let its treatment pass |
| H | broken | the answers hold; it leaks on every answer 4 |

## A: kind `P`

- Level 1: **broken** (L1a). Rests on reading, the open goal `mem_access_2`, and an address sanitizer run.
- Contract: **broken** only through this read (undefined behaviour). With the repair it holds.
- Defect: `read_all` reads `in[i + 1 + SIZE]` before it checks that this byte exists. Input: the 3 bytes `'P' 0 0`, `n = 3`: reads `in[3]`.
- `fixed/A`: the check comes before the read (two lines swapped). Annotations: a count is at most `256 * M`; `get` returns at most 65535; `add` takes 1 to 256; a helper assert for the solvers. New `admit P2: M < 100000`: with P2's bound on `n` alone, 256 for each command could pass 2^64, so the premise on the number of commands is needed.
1. The `admit` is the premise P2: `M` counts only handled `A` and `P` commands (`read_all`, `add`).
2. The largest count, 25,600,000, fits in 4 bytes (`write_all`).
3. The meaning of `P`: `more + 1`, for a new tag and for one that is there (`read_all`, `add`).
- Not read again: `slot_of`, `find`, `drop`, `write_all`, `run`: code unchanged, and their contracts are proved again with the new bound.

## B: kind `R`

- Level 1: **holds**. The open goals were only the missing `loop assigns` for the new variables. Rests on the proof: `tmp/Borig/shelf.c` is the code of `B` unchanged with two more lines of annotation, and `./prove-all tmp/Borig` gives 12 lines `ok`.
- Contract: the answers are right (reading, compared), but the **time bound is broken**. REQUIREMENTS-0 asks for average time proportional to m + b. Each `R` hashes and compares the whole remembered text again, though the `R` itself has only 3 bytes. This does not depend on bad luck with the hash.
- Input: one `A` with 65,535 zero bytes, then 99,998 times `'R' 0 0` (365,532 bytes): 6.5 s. The base takes 0.001 s for the same with `A` in place of `R`. If you do not count the time bound, B is sound, and `tmp/Borig/shelf.c` is the version to take.
- `fixed/B`: `read_all` remembers the item instead of the text. After an `A`, `R` adds 1 to its count; after a `D`, `R` does nothing. `add` returns the item for this. Same input: below 0.001 s. Annotations: `last` is NULL or an item of the shelf; a few helper asserts.
1. `R` after `A`: the item is still on the shelf and at the same place, since only `R` came in between and `items` does not move (`read_all`, `add`).
2. `R` after `D`: the tag is away, so a second `D` changes nothing (`drop`, `find`).
3. `i > 0` means that a command other than `R` came before, since a first `R` gives answer 1 (`read_all`).
- Not read again: `get`, `put`, `slot_of`, `write_all`, `run`: unchanged, and what they need (`shelf`) is proved.

## C: kind `B`, the short form

- Level 1: **holds**. Rests on the proof; `fixed/C` has the same code.
- Contract: **holds** (reading, compared). Nothing is left open; a `B` as the last byte gives answer 1.
- `fixed/C`: annotations only. `slots == n / 2 + 1` and `2 * M <= i`, as the shortest command now has 2 bytes.
1. The meaning of `B`, and that the branch before the check of 3 bytes takes no other kind (`read_all`).
2. Memory is still proportional to the input (`run`).
- Not read again: all other functions: unchanged, and they depend on the size of the arrays only through `slots`.

## D: kind `X`

- Level 1: **broken** (L1b): `it->times * 2` wraps, without a "wanted" comment. Rests on reading, the open goal in `twice`, and a run.
- Contract: **broken**. Inputs: `A` with an empty text, then 32 times `X` with an empty text: the output says count 0. With 64 times `X` the count wraps to 0, which means "taken away": the tag is missing.
- Left open by the request: a count that does not fit in 4 bytes. The author stops at 4294967295 in `add` (`MOST`), but forgot it in `twice`. I would let stopping there pass; the requester should confirm it.
- `fixed/D`: `twice` stops at `MOST` too. Annotations: a contract for `twice`; a count is at most `MOST`.
1. Stopping at `MOST` is acceptable, and is what the comment at `MOST` intends (`add`, `twice`).
2. `X` on a tag that is not there changes nothing (`twice`, `find`).
- Not read again: `get`, `put`, `slot_of`, `drop`, `write_all`, `run`: unchanged; every count is now proved to fit in 4 bytes.

## E: parameter `limit`

- Level 1: **holds**. The open goal was the missing premise that `limit` is NULL or readable; the new `run.h` gives it. The CBMC lines were open only because the harness calls `run` with 5 arguments.
- Contract: **broken** when `limit` points to `*used`. `run.h` does not forbid it, and "limit in, length out" in one variable is a natural call. `*used = 0` comes before `*limit` is read, so the limit becomes 0.
- Input: `'A' 0 0`, `cap = 6`, `size_t u = 6; run(in, 3, out, 6, &u, &u)`: gives 2 instead of 0 with `u == 6`.
- `fixed/E`: the limit is read first (two lines swapped). Annotation: the premise for `limit`, which leaves `limit == used` allowed. `fixed/E/prove-all.sh` differs from the original only in `main` of the harness: `limit` is NULL, a number of its own, or `&used`.
1. `run.h` does not promise that `limit` and `used` are different (`run.h`).
2. `cap` is used only after it was made smaller, and only in `write_all` (`run`).
3. `limit` may also point into `in` or `out`: it is read once, before anything is written (`run`).
- Not read again: everything except `run`: unchanged, and `write_all` is right for every `cap`.

## F: memory back early

- Level 1: **holds**. The ok of the tools was not enough: `write_all` required valid `heads`, which are released by then, and WP does not notice `free`; CBMC replaces `write_all`. So it rested on reading, until the contract was changed.
- Contract: **holds** (reading, compared).
- `fixed/F`: annotations only. `write_all` requires the new predicate `output`, which says nothing about `heads`; the proof then shows that it does not touch them.
1. `write_all` reads `count` and `items` only, never `heads` (`write_all`; now also proved).
2. `output(s)` asks for nothing that is released before the call (`run`, the predicate).
3. The `else` branch releases what one successful allocation gave (`run`; also CBMC).
- Not read again: all functions up to `read_all`: unchanged, and finished before the first `free`.

## G: the place in the output

- Level 1: **holds** by its text. The proof is `ok` unchanged, and the conversion in `put` has its "wanted" comment. But that comment hides the loss of high bits here, so the ok of the tools says nothing about the value.
- Contract: **broken** in a case that the request leaves open: a tag that starts after byte 65535, which 2 bytes cannot hold. The change writes a wrong place with answer 0. I would not let that pass.
- Input: `A` with 65,535 zero bytes, then `A` with `x`, `cap = 80000`: the second tag starts at 65543, but 7 is written.
- `fixed/G`: answer 2 ("the output does not fit") when a tag would start after 65535. This is my choice, and the requester has to confirm it; the alternative is a wider field. Annotation: `check to <= 65535` at the place.
1. The values given to `put` fit: size and count as in the base, the place by the new check (`write_all`, `put`).
2. "Where this tag starts" is the first byte of its record, the size; "0 for the first one" confirms it (`write_all`).
- Not read again: everything except `write_all` and `put`: unchanged, and not dependent on the form of the output.

## H: answer 4

- Level 1: **broken** (L1d). `return 4` leaves `run` before the two `free`. Rests on reading, CBMC (memory leak) and the leak sanitizer.
- Contract: the answers **hold** (reading, compared); only the leak is wrong.
- Input: the empty input, `n = 0`: answer 4, two allocations are never released.
- `fixed/H`: `read_all` returns `bare(s) ? 4 : 0` at its end, and `run` has no early return. Setting `code = 4` in `run` is a line shorter, but then the CBMC harness, which replaces only `read_all` and `write_all`, cannot get through the loop in `bare`. This way `prove-all` stays as it is. Annotations: a contract for `bare`.
1. Answer 4 comes after 1 and 3 and before 2, and `*used` stays 0 (`read_all`, `run`).
2. `bare` looks at every item, and a count of 0 means "taken away" (`bare`, `drop`, `find`).
- Not read again: `get`, `put`, `slot_of`, `add`, `write_all`: unchanged, and called as before.
