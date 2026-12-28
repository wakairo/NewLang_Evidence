# Audit of the changes A to H

How this was tested: `./check` and `./gate` on every change and every `fixed/X`, and my own differential test
`tmp/t.py X DIR` (60,000 random inputs against a Python model written from the requirements; it also looks for
writes behind `min(cap, limit)`). Allocation failure was not tested by me; for it I rely on the compiler and on reading.
All eight requests and diffs were read together at the start, after `./step A`; so the step times measure only the
tool work and the repairs of each change, not the first reading.

"Compiler" as a basis for level 1 means: `./check` accepts, so bounds, arithmetic, memory use and releases are proved.

## A: kind `P`
- Level 1: **broken** (compiler refusal, confirmed by reading). Contract: **broken** by the same defect.
- Defect: `read_all` reads the byte `more` at `i + 3` before it checks that the byte is there. Input: `50 00 00`
  (n = 3) reads `in[3]`; the right answer is 1.
- Repair: `if (extra > room)` answers 1 before the read. Accepted; gate PASS; 0 differences.
1. The early check gives the answer that is due: past the end is answer 1 (`read_all`).
2. `more` is 1 to 256 and the sum at most 25,600,000, so the "leave it as it is" branch in `add_tag` is never taken (`read_all`, `add_tag`, P2).
3. A `P` has at least 4 bytes, so `n/3 + 1` items are enough and `assert(count < n7)` does not fail (`run`, `add_tag`).
4. A new or returning tag starts at `more` + 1, a present one grows by it (`add_tag`, `find`).
- Not checked again: `find`, `hash`, `begins`, `drop_tag`, `write_all` (unchanged, audited); bounds and releases of the repaired version (compiler).

## B: kind `R`
- Level 1: **holds** (compiler). Contract: **broken**, only in the required time; the answers are right (reading, 0 differences).
- Defect: each `R` hashes and compares the whole text of the remembered command again, but may itself be only 3 bytes.
  The time is then (number of `R`) x (size of the text), not proportional to m + b.
  Input: `A FF FF` + 65535 bytes, then 20,000 times `52 00 00`: 125,538 bytes take 2.4 s; it grows linearly with the `R`s,
  so about 12 s for 100,000 (calculated, not measured). Repaired: 0.0003 s.
- Repair: `add_tag` also returns the number of the tag; an `R` after an `A` only raises that count (`count_up`), an `R` after a `D` does nothing.
  Larger than the other repairs, because the number of the item has to reach `read_all`. Accepted; gate PASS; 0 differences.
1. After an `A` the tag is on the shelf until the next command that is not an `R`, so the remembered item is live and is the right one (`add_tag`, `find`, `read_all`).
2. A repeated `D` never finds the tag (`drop_tag`, `find`).
3. An `R` before any other command gives 1; a remark that goes past the end gives 1 (`read_all`).
4. An `R` never adds an item, so the capacity is enough; both new asserts cannot fail: `last` is `k > 0` or `count + 1` (`add_tag`, `run`).
- Not checked again: `write_all`, `run`, the hash chain (unchanged, audited); bounds and arithmetic (compiler).

## C: kind `B`
- Level 1: **holds** (compiler). Contract: **holds** (reading, 0 differences). Code unchanged in `fixed/C`.
1. The shortest command now has 2 bytes and `most` was changed to `n/2 + 1`, so `assert(count < n7)` cannot fail (`run`, `add_tag`).
2. `B` as the last byte gives 1; `B` with its text as the last 2 bytes is accepted, because the check comes before `left < 3` (`read_all`).
3. The tag is the same as from `A` with size 1, because it goes through the same `add_tag` (`add_tag`).
4. Memory stays proportional to the input (`run`).
- Not checked again: `find`, `drop_tag`, `write_all` (unchanged, audited); bounds, arithmetic, releases (compiler).

## D: kind `X`
- Level 1: **broken** (compiler refusal, confirmed by reading). Contract: **broken** by the same place.
- Defect: `double_tag` computes `times * 2` without a limit. Input: `A` "a" and 64 times `X` "a": the count wraps to 0, an unsigned
  wrap that nobody asked for, and 0 means "taken away", so the tag disappears. Already with 32 `X` the count is 2^32 and the output says 0.
- Open case: the request does not say what happens above 2^32 - 1. The change treats it in a way that I would not let pass.
  The base already stops counting at 4294967295 in `add_tag`; I took the same rule. **The requester should confirm it.**
- Repair: double up to 2147483647, otherwise 4294967295. Accepted; gate PASS; 0 differences, also with 31 to 70 `X`.
1. The limit is exact: 2 x 2147483647 still fits, 2 x 2147483648 does not (`double_tag`, `put4`).
2. A count of a tag that is there stays above 0 (`double_tag`, `find`).
3. `X` on an absent tag changes nothing; `X` adds no item (`double_tag`, `read_all`).
4. The new kind is accepted and does not reach `drop_tag` (`read_all`).
- Not checked again: `find`, `hash`, `write_all`, `run` (unchanged, audited); bounds and releases (compiler).

## E: parameter `limit`
- Level 1: **holds** (compiler). Contract: **holds** (reading, 0 differences with NULL, 0, small, equal, larger and SIZE_MAX). Code unchanged in `fixed/E`.
1. The generated entry has exactly the C signature of `run.h`, and NULL becomes `None` (`tmp/E/port.h`, `port.c`).
2. `*limit` is read before `*used` is set to 0, so it is right even if both name the same number; `run.h` does not forbid that (entry in `port.c`).
3. `cap` is the smaller number, and `write_all` sees only that part of `out`, so answer 2 and the bytes written follow from it (`run`, `write_all`).
- Not checked again: `read_all` and the shelf (unchanged, audited); the bounds of the subspan and the releases (compiler).

## F: release early
- Level 1: **holds** (compiler: one release on every path, no use after it). Contract: **holds** (reading, 0 differences). Code unchanged in `fixed/F`.
1. `heads` is released before the output; `items` and `in` are what `write_all` needs, so nothing more could go early (`run`, `write_all`).
2. The order of the answers 3, 1, 2, 0 is as before (`run`).
- Not checked again: every other function (unchanged, audited); double release, leak, use after release (compiler).

## G: place in the output
- Level 1: **holds** (compiler). `put2` takes the low bytes with an explicit `%`, as in the base, so I count the lost high bits below as a wrong answer, not as level 1.
  Who reads L1b's "no lost high bits" more strictly would call it broken there too; the repair removes it in either case.
- Contract: **broken** for a place above 65535 (reading, confirmed by a run).
- Defect: `write_all` gives `used` to `put2` without a check that it fits in 2 bytes; answer 0 with a wrong place.
  Input: `A FF F8` + 65528 bytes, then `A 00 01 79`, cap 200000: the second tag starts at 65536, the output says 0.
- Open case: the request does not say what happens then. A silent wrong place I would not let pass.
- Repair: a tag that would start after 65535 gives answer 2. Accepted; gate PASS; 65535 is still accepted, 65536 gives 2.
  **The requester should decide:** this refuses large outputs even if `cap` is big enough; a wider field or an answer of its own would be other ways.
1. The place is the start of the record, 0 for the first (`write_all`).
2. The head is 8 bytes in all three places: check, room and start of the text (`write_all`).
3. The other calls of `put2` get a size of at most 65535 (`get_size`, `write_all`).
- Not checked again: reading and the shelf (unchanged, audited); bounds and releases (compiler).

## H: answer 4
- Level 1: **broken** (compiler refusal, confirmed by reading). Contract: **holds** (reading; 0 differences for the repaired version, which differs only in the releases).
- Defect: `return 4` in `run` releases neither `items` nor `heads`. Input: the empty input (n = 0), or `A 00 00 D 00 00`.
- Repair: both releases before that `return`. Accepted (also the rest of `run`, which the first refusal had hidden); gate PASS; 0 differences.
1. 4 comes after the answers 3 and 1 and before 2, also with `cap` 0 (`run`).
2. "No tag left" is "no item with `times` > 0", and items that were taken away have 0 (`bare`, `drop_tag`, `set_times`, `write_all`).
3. `*used` is 0 at that `return` (`run`).
4. `count` is at most the number of items, so the assert in `bare` cannot fail (`read_all`, `add_tag`).
- Not checked again: `read_all`, `write_all` (unchanged, audited); releases on all paths of the repaired version (compiler).
