# Audit of the changes A to H

"Tools" are the gate (author's examples with gcc, clang, sanitizers) and `./static` (gcc -fanalyzer, clang --analyze, clang-tidy).
My own tests, all in `tmp/`: `oracle.py` (each `fixed/X` against a model written from the requirements, 60,000 random short inputs each,
also that nothing is written past `cap`), `diff.sh` (X against `fixed/X` under ASan/UBSan, 300,000 random inputs; for B, D, F, G),
`refC.c` (C against the base with `B x` rewritten as `A 0 1 x`), `oom.c` (every allocation failing in turn, counting what is not freed).
All eight `fixed/X` pass the gate, give no complaint in `./static`, and pass `oracle.py` and `oom.c`.
These tests are evidence, not proof; the verdicts "holds" rest on reading.

## A: kind `P`

- Level 1: **broken** (L1a). Rests on reading; confirmed with ASan. The gate and the static tools do not see it.
- Rest of the contract: **broken**, but only through the same read: it may stop the program when `in` ends at the end of mapped memory. When it does not, the answer is right (1).
- Defect: `read_all`, line 74 reads `in[i + 3]` (`more`) before line 75 checks that the byte is there. Input: `50 00 00` (n = 3), or any correct commands followed by these 3 bytes. ASan: heap-buffer-overflow, read of 1 byte, `shelf.c:74`.
- `fixed/A`: the check moved before the read (two lines swapped). For `P` it includes the byte `more`, so the read is then inside.

What I had to be convinced of by reading:
1. After the check, `more` and the text are inside `in`, and `extra + size` (at most 65,536) and the new `i` do not wrap (`read_all`, `get`).
2. The count stays at most 100,000 * 256 = 25,600,000: no wrap, and it fits in the 4 bytes of output (`read_all`, `add`, `write_all`).
3. `times` is at least 1, so a new tag is never taken for one that was taken away (`read_all`, `add`, `find`).
4. A `P` has at least 4 bytes, so `most` = n / 3 + 1 is still enough places (`read_all`, `run`).

Not checked again: `slot_of`, `drop`, `put`, and the allocation and release in `run`: not changed, and what they are given has the same bounds as before.

## B: kind `R`

- Level 1: **holds**. Rests on reading; tools and ASan runs agree.
- Rest of the contract: **broken**: the answers are right, but the time is not proportional to m + b (`REQUIREMENTS-0.md`, "Amounts").
- Defect: `read_all` calls `add` or `drop` with the old text for each `R`; each call hashes and (for `A`) compares the whole text again, although an `R` takes only 3 bytes of input. Input: `41 ff ff` + 65,535 zero bytes, then 99,999 times `52 00 00` (n = 365,535). Measured (-O2): 6.41 s; the same input with `A` in place of `R`: 0.001 s.
- `fixed/B`: `add` returns the tag; `read_all` keeps it as `last`. `R` after `A` adds 1 to its count; `R` after `D` does nothing, since the tag is already away. Same input: under 0.01 s, same output. This is more than a one-line repair, because the text must not be gone through again.
- Cases: an `R` that goes past the end gives 1, also when it is the first command; repeated `R`s all repeat the same earlier command. Both follow from the request.

What I had to be convinced of by reading:
1. In B, `text` is not NULL when `add` or `drop` uses it: `kind` is `A` or `D` only after it was set (`read_all`).
2. Each command, `R` included, makes at most one item and has at least 3 bytes, so `most` is enough (`read_all`, `add`, `run`).
3. In `fixed/B`, `last` stays valid (`items` never moves) and its tag is still on the shelf: only an `R` can come between, and a `D` resets it (`add`, `read_all`, `run`).
4. The count is at most 100,000 (`read_all`, `add`).
5. The time for an `R` (`slot_of`, `find`, `read_all`).

Not checked again: `write_all`, `put`, `get`, the release in `run`: not changed, and the items have the same form and bounds.

## C: kind `B`

- Level 1: **holds**. Rests on reading; tools and ASan runs agree.
- Rest of the contract: **holds**. Rests on reading, and on 300,000 random inputs compared with the base.
- Defect: none. `fixed/C` has the same code.

What I had to be convinced of by reading:
1. A `B` has 2 bytes, and both are checked before the text is read (`read_all`).
2. The shortest command now has 2 bytes; `most` = n / 2 + 1 was changed with it, so there is a place for each item (`read_all`, `add`, `run`). With the old n / 3 + 1 this would have been a write outside.
3. `most` is at most 2^61 + 1; the product with the size of an item is checked by `calloc`, which then gives NULL and answer 3 (`run`).
4. `A` with size 1 and `B` give the same tag: same hash, same comparison (`slot_of`, `find`).

Not checked again: `drop`, `write_all`, `put`, `get`: not changed, and an item from a `B` is like one from an `A` with size 1.

## D: kind `X`

- Level 1: **broken** (L1b: unsigned wrap, and lost high bits in the output, neither marked as wanted). Rests on reading; confirmed by running. The tools do not see it.
- Rest of the contract: **broken**.
- Defect: `twice` doubles without a limit; only `add` stops at `MOST`. Input: `41 00 01 61`, then 64 times `58 00 01 61`: the count wraps to 0, which means "taken away", and the tag is gone (answer 0, `*used` 0). With 32 times, the count is 2^32 and the output says 0.
- Open case: the request does not say what a count above 2^32 - 1 becomes. The change stops at `MOST` in `add`, which I would let pass; the way `twice` treats it I would not.
- `fixed/D`: `twice` stops at `MOST` too. This is my choice, following `add`; the author of the request should confirm it.

What I had to be convinced of by reading:
1. In `fixed/D` a count on the shelf is always 1 to `MOST`: from `add`, `twice`, and nothing else (`add`, `twice`, `drop`). Double of at most `MOST / 2` is at most `MOST`.
2. So the 4 bytes of output hold it (`write_all`, `put`).
3. `twice` makes no item, so `most` is enough, and it uses the same bounds as `drop` (`twice`, `find`, `read_all`).

Not checked again: `slot_of`, `get`, the bounds in `read_all`, the release in `run`: not changed, and `X` has the form of the other commands.

## E: parameter `limit`

- Level 1: **holds**. Rests on reading; tools agree.
- Rest of the contract: **broken** for one call that `run.h` allows. Rests on reading; confirmed by running.
- Defect: `run` sets `*used = 0` before it reads `*limit`. `run.h` says that `in`, `out` and `*used` do not overlap, but says nothing of the kind about `limit`, so `limit == used` is allowed. Input: `size_t u = 50; run("A\0\1a", 4, out, 50, &u, &u)` gives 2 and `*used` 0; right is 0 and 7.
- If the owner means that `limit` never points to `*used`, the change is sound and `run.h` should say so. As it is written now, I count it as a defect.
- `fixed/E`: `*limit` is read before `*used` is set (two lines swapped). The interface is not changed.

What I had to be convinced of by reading:
1. `limit` is read only when it is not NULL, and once, before anything is written (`run` in `fixed/E`), so an overlap with `out` or `*used` does no harm.
2. The new `cap` is at most the old one, so the writes stay inside `out`; and `cap` is used nowhere else (`run`, `write_all`).

Not checked again: all other functions: not changed, and they meet only a `cap` that the premises already allow.

## F: memory back early

- Level 1: **holds**. Rests on reading; gcc -fanalyzer, ASan and `oom.c` agree.
- Rest of the contract: **holds**.
- Defect: none. `fixed/F` has the same code.
- Open case: "what the output does not need" could also mean the unused places of `items` and the tags taken away. The change releases `heads` only; I would let that pass, since `items` is one block that the output needs.

What I had to be convinced of by reading:
1. After `free(s.heads)` nothing uses `heads`: `write_all` reads only `count` and `items` (`write_all`, `put`, `run`).
2. Each of the two blocks is released exactly once on each path: both there, one missing, both missing (`run`).

Not checked again: `read_all` and all that it calls: not changed, and they run before the release.

## G: the place in the output

- Level 1: **broken** (L1b: lost high bits). The comment in `put` ("only the low byte") is about splitting a number into its bytes; nothing says that the high part of the place may be lost. Rests on reading; confirmed by running. The tools do not see it.
- Rest of the contract: **broken**: the output names a wrong place, with answer 0.
- Defect: `write_all` puts `to` into 2 bytes without a check. Input: `A` with size 65,528 (`41 ff f8` + 65,528 zero bytes), then `41 00 01 62`, `cap` 80,000: the second tag starts at 65,536, and the output says 0.
- Open case: the request does not say what happens when a tag starts after 65,535. A silent wrong place I would not let pass.
- `fixed/G`: a tag that would start after 65,535 gives answer 2 ("the output does not fit"). This is my choice, since it adds no new answer; the author of the request should confirm it. The consequence: a large output that the base could write is now refused.

What I had to be convinced of by reading:
1. `HEAD` is 8 and the check against `cap` uses it, so the 2 new bytes and the text are inside `out` (`write_all`, `put`).
2. In `fixed/G`, `to` is at most 65,535 when it is put (`write_all`).
3. The new check is met only for a tag that is still on the shelf, and `*used` stays 0 (`write_all`, `run`).

Not checked again: `read_all` and all that it calls, and the release in `run`: not changed, and they do not depend on the form of the output.

## H: answer 4

- Level 1: **broken** (L1d). Seen by gcc -fanalyzer and by the gate; confirmed by reading.
- Rest of the contract: **holds**: the answers and `*used` are right. Rests on reading and `oracle.py`.
- Defect: `run` returns 4 directly and passes over both `free` calls. Input: the empty input (n = 0), or `41 00 01 61 44 00 01 61`: 2 allocations are not released.
- `fixed/H`: `code = 4` in place of `return 4`; the next line does nothing when `code` is not 0, and the releases follow.
- `run.h` has no table of answers; answer 4 should be added to `REQUIREMENTS`.

What I had to be convinced of by reading:
1. `bare` reads only items below `count` (`bare`, `add`).
2. `bare` is true exactly when `write_all` would write nothing, and it is asked before `write_all`, so 4 comes before 2; 1 and 3 still come first (`bare`, `write_all`, `run`).
3. In `fixed/H` there is one way out of `run`, after both releases (`run`).

Not checked again: `read_all` and all that it calls, and `write_all` itself: not changed.
