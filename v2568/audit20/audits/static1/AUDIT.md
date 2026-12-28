# Audit of the changes A to H

What the tools here can and cannot say: a silent analyzer and a passed gate are not a proof. Every `holds` below rests on my reading; tests and tools only support it. No prover was used.

`fixed/*` all pass `./gate` and `./static` without a complaint. In addition each was compared with a simple list model written from the requests (`tmp/fuzz.c`): 400,000 random short inputs each, under ASan, UBSan and leak check, with buffers of the exact size, small `cap`, and a failure of the first or the second allocation. No difference. (Order: this comparison was made after the eight changes had been read, not during each one. The model saturates the count for G as the change does, and the inputs are too short to reach the 65,535 limit of E; that was tested on its own.)

Not run: MemorySanitizer (its runtime is not installed); inputs near the size limits of P2.

## A: short form `B`

- Level 1: **broken**. Rests on reading, confirmed by ASan. No tool of `TOOLS.txt` complained and the author's examples pass.
- Rest of the contract: **broken** by the same defect (the run can crash or give anything); the parsing itself is right.
- Defect: `run`, `most = n / (1 + SIZE) + 1`. This takes 3 bytes as the shortest command; `B` has 2. `add` then writes past `items`. Input: `BaBbBcBd` (n = 8): room for 3 items, 4 are added. ASan: heap-buffer-overflow, write in `add`, line 58.
- `fixed/A`: `most = n / 2 + 1`. Memory is still proportional to the input.
- Read:
  1. Every command takes at least 2 bytes and adds at most one item, so `count` <= n / 2 < `most` before each write to `items` (`read_all`, `add`, `run`).
  2. The short form reads `in[i + 1]` only after `n - i >= 2`, and `i` stays <= `n` (`read_all`).
  3. `n / 2 + 1` does not wrap; a product too large for `calloc` gives NULL and answer 3 (`run`).
  4. `B` is tested before the 3-byte check, so a `B` at the end of the input is accepted, and a lone `B` gives 1 (`read_all`).
- Not read again: `get`, `put`, `slot_of`, `find`, `drop`, `write_all`; unchanged, and they need only valid items and links, `slots` > 0 and texts inside `in`, which still hold.

## B: repeat `R`

- Level 1: **broken** (L1c). Rests on reading; gcc, clang and clang-tidy report the same place, and here they are right.
- Rest of the contract: **broken**: an `R` before any other command must give 1, but the answer depends on a value that was never written.
- Defect: `read_all`, `kind`, `text`, `length` have no first value and are read when the first command is an `R`. Input: `52 00 00` (`R`, size 0).
- `fixed/B`: `kind = 0`, `text = in`, `length = 0`. Kind 0 is neither `A` nor `D`, so the existing branch returns 1.
- Read:
  1. The three variables are always set together, and `text`/`length` are used only if `kind` is `A` or `D`, so only after a real command (`read_all`).
  2. `text` points into `in`, which lives for the whole run, and its range was checked when it was stored (`read_all`).
  3. An `R` has at least 3 bytes and adds at most one item, so the size of `items` is still enough (`read_all`, `add`, `run`).
  4. The size of an `R` is checked like the others, and an unknown kind still gives 1 at once, so `kind` never keeps one (`read_all`).
- Not read again: `find`, `drop`, `slot_of`, `get`, `put`, `write_all`; unchanged, with the same conditions on their arguments.

## C: `limit`

- Level 1: **broken**. Rests on reading, confirmed by UBSan/ASan. The tools of `TOOLS.txt` and the author's examples did not show it.
- Rest of the contract: **broken** (stops for a NULL that `run.h` allows).
- Defect 1: `run`, `*limit` is read without a test for NULL. Input: any call with `limit == NULL`, such as n = 4, `41 00 01 61`, cap = 10.
- Defect 2 (open case, small): `*used = 0` is written before `*limit` is read. `run.h` does not forbid `limit == used`; then the limit is read as 0. Input: the same command, cap = 10, `u = 10`, `run(..., &u, &u)`: gives 2 instead of 0. Not a matter of level 1. If callers are not meant to do this, `run.h` should say so.
- `fixed/C`: `if (limit && *limit < cap) cap = *limit;`, placed before `*used = 0`. One moved and extended line; it settles both.
- Read:
  1. `*limit` is read only if not NULL, and once, before anything is written, so it does not matter what it overlaps (`run`).
  2. `cap` only gets smaller, so what `write_all` writes stays inside `out` (`run`, `write_all`).
- Not read again: everything else; the change touches only the value of `cap`.

## D: answer 4

- Level 1: **holds**. Rests on reading; the tools are silent.
- Rest of the contract: **holds**. Rests on reading and the comparison with the model.
- `fixed/D`: the same code as `D`.
- Read:
  1. `bare` reads only items below `count`, all written by `add` (`bare`, `add`).
  2. `times` is 0 exactly for tags taken away, so `bare` is true exactly when no tag is left, also for an empty input (`bare`, `add`, `drop`).
  3. Order of the answers: 1 and 3 stay before 4, and 4 before 2. When 4 is given, `write_all` is not called, `*used` stays 0, and both blocks are released (`run`).
- Not read again: `read_all`, `find`, `slot_of`, `get`, `put`, `write_all`; unchanged, and `bare` changes nothing they use.

## E: the place of the tag

- Level 1: **holds**. Rests on reading; the tools are silent.
- Rest of the contract: **holds**, with one open case.
- Open case: the request does not say what happens when a tag starts after byte 65,535, which 2 bytes cannot hold. The change gives answer 2, even if `cap` is large enough. I would let it pass: no wrong place is written, and no other answer fits better. But the documented meaning of answer 2 ("does not fit in `cap`") is stretched, so the requirements should say it. Input: a tag of 65,528 bytes, then a tag of 1 byte, cap = 200,000: answer 2. With 65,527 bytes the second place is `ff ff` and the answer is 0.
- `fixed/E`: the same code as `E`.
- Read:
  1. `HEAD` = 8 is used in the check of `cap`, for the start of the text and for the step, and the 2 + 4 + 2 bytes fill it without overlap (`write_all`, `put`).
  2. `to` <= 65,535 when the place is written, so no high bits are lost (`write_all`, `put`).
  3. `to` <= `cap` always, so `cap - to` does not wrap (`write_all`).
  4. On the early return, `*used` is still 0 and the blocks are released (`write_all`, `run`).
- Not read again: `read_all`, `add`, `drop`, `find`, `slot_of`, `get`; unchanged, and the change is only in the output.

## F: `P` with a number

- Level 1: **holds**. Rests on reading; the tools are silent.
- Rest of the contract: **holds**. Rests on reading and the comparison with the model.
- `fixed/F`: the same code as `F`.
- Read:
  1. `extra + size` is compared with what is left before `more` is read, so `more` and the text are inside `in`; the sum is at most 65,536 (`read_all`, `get`).
  2. A `P` has at least 4 bytes and adds at most one item, so the size of `items` is enough (`read_all`, `add`, `run`).
  3. The count is at most 100,000 * 256 = 25,600,000, which fits in 4 bytes, so `put` loses nothing (`add`, `write_all`, `put`).
  4. `times` is at least 1, so a new item is never taken for one that was taken away (`read_all`, `add`, `find`).
  5. `A` and `D` behave as before (`extra` = 0, `times` = 1), and an unknown kind still gives 1 (`read_all`).
- Not read again: `slot_of`, `drop`; unchanged. `find` only for point 4.

## G: doubling `X`

- Level 1: **holds**. Rests on reading; the tools are silent.
- Rest of the contract: **holds**, with one open case.
- Open case: the request does not say what happens when the count passes 4,294,967,295. The change keeps it at that number, for `X` and for `A`. I would let it pass: it is the largest number the output can hold, nothing wraps, and the tag never seems to be taken away. The answer is then not the true count and the caller is not told, so the requirements should say it. Input: `A` "a", then 32 times `X` "a": the count is `ff ff ff ff`, not 2^32.
- `fixed/G`: the same code as `G`.
- Read:
  1. `times` <= `MOST` always: `twice` doubles only up to `MOST / 2`, and `add` adds 1 only below `MOST`; so nothing wraps and `put` loses nothing (`twice`, `add`, `write_all`, `put`).
  2. Doubling never gives 0, so a tag on the shelf stays there (`twice`, `find`).
  3. `twice` does nothing if the tag is absent or was taken away (`twice`, `find`).
  4. `X` adds no item and has the size check of the others (`read_all`).
- Not read again: `slot_of`, `drop`, `get`; unchanged. `run` is unchanged, and its size of `items` depends only on `add`.

## H: memory back early

- Level 1: **broken** (L1a). Rests on reading; clang and clang-tidy report it, ASan confirms it, and the author's own examples fail.
- Rest of the contract: **broken**: the answers change (2 instead of 0 in the examples).
- Defect: `run` releases `s.items` before `write_all`, which reads the items. Input: `41 00 01 61` with cap = 1000: heap-use-after-free, read in `write_all`, line 89.
- `fixed/H`: `free(s.items)` moved to after `write_all`; `heads` is still released early. This keeps the request: the output needs the items, and does not need `heads`.
- Open point, not a defect: the items of tags that were taken away also stay until the end. The request could be read as wanting those back too, but that needs a further allocation or a move of the items.
- Read:
  1. `write_all` uses `items` and `count`, never `heads` or `slots` (`write_all`).
  2. Each block is released exactly once on each path: both allocated, one failed, both failed, and for answers 0, 1 and 2 (`run`; `write_all` has no way out other than return).
- Not read again: `read_all`, `add`, `drop`, `find`, `slot_of`, `get`, `put`; unchanged, and all calls that use `heads` end before it is released.
