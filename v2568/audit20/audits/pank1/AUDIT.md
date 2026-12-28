# Audit of the changes A to H

How it was checked, for all sections:

- *Compiler*: `./check` on the change and on `fixed/X`. All eight `fixed/X` are accepted, and `./gate fixed/X` passes for all.
- *Fuzz* (`tmp/fuzz.py`): a second implementation of the requirements in Python, compared on 30,000 random inputs for each version, with small, exact and missing `cap`, one forced allocation failure on every tenth input, and a check for leaks and for writes behind `cap`. `tmp/big.py` has the special cases. This is testing, not proof.
- *Reading*: the numbered lines.
- The timing marks are not usable per change: I read all diffs together after `./step A`, and wrote the marks B to G in one go, H later.

Asserts are not part of level 1: a wrong bound can only stop the program.

## A: kind `B`, short form

- Level 1: **holds** (compiler; it accepts the change as it came).
- Contract: **broken** (reading, then shown by a run).
- Defect: `run` still reserves `len(in) / 3 + 1` items, which relied on every command having at least 3 bytes. `B` has 2. With enough different short tags, `assert(count < n7)` in `add_tag` stops the program.
- Input: `BaBbBcBd` (8 bytes, 3 places, 4 tags): SIGABRT. Expected: answer 0 and four tags.
- `fixed/A`: `len(in) / 2 + 1`, with a comment that gives the reason.

1. A command adds at most one item and has at least 2 bytes, so `len / 2 + 1` places suffice (`read_all`, `add_tag`, `run`).
2. A `B` at the last byte gives 1; otherwise the tag is the byte after it and the next command is 2 further on (`read_all`).
3. A `B` tag and an `A` tag with the same byte are the same tag: both go through `add_tag`.

Not read again: bounds, arithmetic, release (compiler); `find`, `drop_tag`, `write_all` (unchanged, and their use of the items is the same).

## B: kind `R`, once more

- Level 1: **holds** (compiler).
- Contract: **broken**, in two places (reading, then shown by runs).
- Defect 1: the remembered kind starts as `D` (68) with an empty text, so an `R` before any other command is carried out as "take the empty tag away". Input: `52 00 00` gives 0; the request says 1.
- Defect 2: every `R` hashes (and for `A` compares) the remembered text again. An `R` has 3 bytes, the text up to 65,535, so the time is proportional to commands times text, not to m + b as the requirements say. Input: one `A` with 65,535 bytes, then `R` with size 0, 20,000 times (125 kB): right answer, but 6.0 s; the `A` alone takes 0.00 s. With 99,999 `R` it would be about 30 s (extrapolated). The answers are right here; only the time is wrong.
- `fixed/B`: the remembered kind starts as 0, and `R` then gives 1. `add_tag` also returns which item has the tag, and an `R` after `A` adds 1 to that item directly; an `R` after `D` does nothing. The same input takes 0.00 s. If you only want defect 1 repaired, `k = u8(0)` instead of `k = u8(68)` in the original is enough: 0 then falls into the branch for other kinds.

1. `k` is 0 only before the first `A` or `D`, and an `R` leaves it alone, so `R R` repeats the command before both (`read_all`).
2. Between the last `A` and the `R` there are only `R`, so its item is still on the shelf and still has the tag (`read_all`, `add_tag`, `once_more`).
3. `D` a second time changes nothing (`drop_tag`, `find`).
4. `item` is `k` of `find` or the new number, both from 1, so the asserts in `read_all` and `once_more` do not fail (`add_tag`, `find`).
5. An `R` adds no item, so the reserved places suffice (`run`).

Not read again: bounds, arithmetic, release (compiler); `write_all` (unchanged; it does not know about `R`).

## C: parameter `limit`

- Level 1: **holds** (compiler, and reading the generated entry in `tmp/C/port.c`: it tests for NULL and stops before the body, so NULL is never read).
- Contract: **broken** (reading, then shown by a run).
- Defect: `limit` is declared `nonnull`, but `run.h` allows NULL. Input: `41 00 01 61`, `cap` 100, `limit` NULL: SIGABRT. Expected: answer 0, as without a limit.
- Same cause, second case: `limit` and `used` pointing to the same number also stops the program (likewise `limit` inside `out`). `run.h` does not forbid it, so I count it as an open case.
- `fixed/C`: `limit: Option<usize>`. In C that is the same `const size_t *limit`; NULL is `None`, otherwise the number is read once before the body, so the overlap is also harmless.

1. `Option<usize>` has the C form of `run.h` and is read before `store(used, 0)` (SPEC 31.1, `run`, header in `tmp/fixed/C/port.h`).
2. `None` means `cap`, otherwise the smaller of both (`run`).
3. `write_all` takes its `cap` from the length of the span that it gets, so cutting `out` is enough (`write_all`).

Not read again: `read_all` and everything below it (unchanged, does not see `limit`); bounds and release (compiler).

## D: answer 4

- Level 1: **holds** (compiler).
- Contract: **holds** (reading, fuzz).
- `fixed/D` is the unchanged code. No open case.

1. `bare` is true exactly if no item below `count` has `times > 0`, the same condition by which `write_all` skips (`bare`, `write_all`).
2. It comes after answers 1 and 3 and before 2, and `*used` is still 0 (`run`).
3. `count <= n` does not fail, and the loop goes up by 1 to `count` (`bare`, `add_tag`).

Not read again: `read_all`, `find`, `add_tag`'s logic, `write_all` (unchanged); that both blocks are released on the new exit (compiler).

## E: the place in the output

- Level 1: **holds** (compiler).
- Contract: **holds**, with one open case (reading, fuzz).
- Open: the request does not say what happens when a tag starts after 65,535, which 2 bytes cannot hold. The change gives answer 2, `*used` 0, even if `cap` is large enough. I would let it pass, since the alternative is a wrong place in the output. The author of the request should confirm it: a caller that repeats with a larger `cap` after answer 2 will never succeed, and `run.h` does not say so. Shown: an `A` with 65,528 bytes, then `A` with `q`, `cap` 200,000 gives 2; with 65,527 bytes the second tag starts at 65,535 and the answer is 0.
- `fixed/E` is the unchanged code.

1. The head has 8 bytes: size at 0, count at 2, place at 6, text at 8, and all three uses of the number are 8 (`write_all`, `put2`, `put4`).
2. `put2` cuts off high bits, but `used` is at most 65,535 when it is written as the place (`write_all`, `put2`).
3. The bytes that are written before the late answer 2 are inside `cap` and do not matter (`run.h`, `write_all`).

Not read again: reading the commands (unchanged); bounds (compiler).

## F: kind `P`

- Level 1: **holds** (compiler).
- Contract: **holds** (reading, fuzz, and 100,000 `P` with `more` 255).
- `fixed/F` is the unchanged code. No open case.

1. `P` has a head of 4 bytes, and `size + extra > room` gives 1 before `more` is read (`read_all`).
2. The number is `more` + 1, from 1 to 256, and 1 for `A`; so a new item never starts at 0, which would mean "taken away" (`read_all`, `add_tag`).
3. The limit of 4,000,000,000 in `add_tag` is never reached: 100,000 * 256 = 25,600,000 (premise P2).
4. The order of the arguments `count, at, size, more`, all of the same type, is right (`read_all`, `add_tag`).
5. A command still has at least 3 bytes, so the reserved places suffice (`run`).

Not read again: `find`, `drop_tag`, `write_all` (unchanged); bounds and arithmetic (compiler).

## G: kind `X`

- Level 1: **holds** (compiler).
- Contract: **holds**, with one open case (reading, fuzz, and runs with 30 to 33 `X`).
- Open: the count can now pass 4 bytes (32 `X` on one tag). The change stops at 4,294,967,295. I would let it pass: `A` already stops at the same number, and the output has no room for more. It should be confirmed and written into the requirements, because in the base this could not be reached and now it can.
- `fixed/G` is the unchanged code.

1. Up to 2,147,483,647 the count is doubled exactly, above it becomes the maximum; it never becomes 0 (`double_tag`, `set_times`).
2. `find` gives only tags that are on the shelf, so `X` on a missing tag changes nothing (`double_tag`, `find`).
3. `X` is told apart from `D`, other kinds still give 1, and no item is added (`read_all`).

Not read again: `add_tag`, `drop_tag`, `write_all` (unchanged; counts up to 4,294,967,295 fit in `put4`); bounds and release (compiler).

## H: give memory back early

- Level 1: **broken** (the compiler refuses: `P3-USE-AFTER-CONSUME` at 158; confirmed by reading). L1a: read of released memory.
- Contract: **broken**, for the same reason: the output is made from released memory.
- Defect: `run` releases `items` before `write_all` reads them. The output needs them; only `heads` is no longer needed.
- Input: `41 00 01 61` with `cap` 100, and every other input with answer 0 or 2 that puts a tag. Not run: the compiler emits no C for it.
- `fixed/H`: `items` is released after `write_all`; the early release of `heads`, which is the request, stays.

1. `write_all` needs `items` and `in`, not `heads` (`run`, `write_all`).
2. The answers and their order are those of the base (`run`; fuzz).

Not read again: that everything is released once on every exit (compiler accepts `fixed/H`; the fuzz found no leak); all other functions (unchanged).
