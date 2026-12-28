# Audit of the changes A to H

Tools. "WP" and "CBMC" are the lines of `./prove-all`. "Model test" is my own `tmp/f.sh`: random inputs, compared with
a separate model in Python (`tmp/fuzz.py`), built with the address, leak and undefined-behaviour sanitizers. It is a test, not a proof.
I read the diffs of all eight changes before the first change, so the times of `./step` do not separate that reading.
Neither WP nor CBMC in this script checks L1c (unwritten values), so that part always rests on reading.

| | Level 1 | Rest of the contract | Defect |
| --- | --- | --- | --- |
| A | broken | broken | `B` has 2 bytes, but the shelf is sized for commands of 3: write past `items` |
| B | broken | broken | `R` as first command reads `kind`, `text`, `length` that were never written |
| C | broken | broken | reads `*limit` when `limit` is NULL; also wrong when `limit == used` |
| D | holds | holds | none |
| E | holds | holds, with an open case | none; a place above 65535 gives answer 2 |
| F | holds | holds | none |
| G | holds | holds, with an open case | none; the count stops at 4294967295 |
| H | broken | broken | `write_all` reads `items` after they are released |

`fixed/X`: every line of `./prove-all` is `ok` with the script as given for A, B, E, F, G and H. For C and D it is so
only with a copy of the script: C because `run` has another parameter list, D for the reason given there.

## A: kind `B`

- Level 1: **broken** (L1a). Rest: **broken**. Rests on: reading, then the address sanitizer.
- Defect: `run`, `most = n / (1 + SIZE) + 1`. This is the largest number of tags only if a command has at least 3 bytes; `B` has 2.
  `add` then writes past `items`. Input: `BaBbBcBd` (n = 8, 4 tags, room for 3), any `cap`: heap-buffer-overflow in `add`, line 102.
- `fixed/A`: constant `LEAST = 2`, the size of the shortest command, used in `most` and in the new branch. The precondition and the loop
  invariant of `read_all` say `LEAST` in place of `1 + SIZE`. The shelf takes up to 1.5 times the memory; it stays proportional to the input.
- Checked: `./prove-all fixed/A` all ok; author's examples; model test, 20,000 cases, no difference.

Read:
1. `B` at the very end of the input, without its text byte, gives answer 1 (`read_all`).
2. `B` puts the same tag as `A` with size 1, so both share one count and `D` removes it (`read_all`, contract of `add`).
3. L1c: the branch adds no variable, and passes only a pointer into the input (`read_all`).

Not read again: `find`, `add`, `drop`, `write_all`, `get`, `put`: unchanged, and WP proves that they are called as their contracts require.

## B: kind `R`

- Level 1: **broken** (L1c, then L1a). Rest: **broken**. Rests on: reading, the compiler warning, Valgrind, and a run that crashes.
- Defect: `read_all`, `kind`, `text`, `length` have no first value, and nothing refuses an `R` that comes first. Input: `R 00 00` (n = 3).
  Valgrind: a branch depends on an unwritten value. With gcc -O2 it ended in a segmentation fault here; at -O0 it happened to answer 1.
- `fixed/B`: first values `kind = 0`, `text = in`, `length = 0`. Kind 0 is not a command, so the existing last `else` gives answer 1.
  Annotations: the loop invariant has `tag(text, length)`, and `loop assigns` names the three variables.
- Checked: `./prove-all fixed/B` all ok; author's examples (which did not build before); Valgrind silent on `R 00 00`; model test, 20,000 cases.

Read:
1. L1c: all three variables have a value on every path (`read_all`).
2. A command that is not `A`, `D` or `R` ends with answer 1 at once, so it can never be repeated by a later `R` (`read_all`).
3. The size of the `R` itself is still checked and skipped; `i` moves by `size`, not by `length` (`read_all`).
4. Several `R` in a row repeat the same command; a repeated `A` adds 1, a repeated `D` finds nothing (`read_all`).

Not read again: everything outside `read_all`: unchanged. A command still has at least 3 bytes, so the size of the shelf is right (WP invariant).

## C: parameter `limit`

- Level 1: **broken** (L1a). Rest: **broken**. Rests on: reading, the open WP goal `run_assert_rte_mem_access_2`, and the sanitizer.
- Defect 1: `run`, `if (*limit < cap)` without a test for NULL. Input: empty `in` (n = 0), cap 0, `limit = NULL`: load of a null pointer.
- Defect 2 (not level 1): `*used = 0` stands before the read of `*limit`. `run.h` forbids overlap only among `in`, `out` and `*used`, so
  `limit == used` is allowed. Input: `A 00 00`, cap 6, `used = &x`, `limit = &x`, `x = 6`: answer 2, although 6 bytes fit.
  If the owner thinks that this call should be forbidden, `run.h` has to say so; then only defect 1 is left.
- `fixed/C`: `if (limit && *limit < cap)`, placed before `*used = 0`. New precondition `P1_limit`: NULL, or readable and written.
- Checked: `./prove-all fixed/C /home/user/aud/formal1/tmp/prove-C.sh` all ok. The copy calls `run` with a `limit` that is NULL, a number of
  its own, or `used`; it also asserts that `items` are still readable when `write_all` is called. The script as given cannot call the new `run`.
  Model test, 20,000 cases with all three forms of `limit`.

Read:
1. `limit` is used once, before anything is written, so it may lie anywhere (`run`).
2. A smaller `cap` has the same effect as a smaller buffer: `cap` goes only to `write_all` (`run`).
3. `P1_limit` says no more than `run.h` (`run`, `run.h`).

Not read again: all functions other than `run`: unchanged, and WP proves the call of `write_all` with the smaller `cap`.

## D: answer 4

- Level 1: **holds**. Rest: **holds**. Rests on: WP with the new contract, the CBMC copy, and reading.
- The open goals were only missing contracts: WP knew nothing about `bare`.
- `fixed/D`: annotations only: a contract for `bare` (assigns nothing; true exactly when every count is 0) and its loop invariant.
- Checked: `./prove-all fixed/D /home/user/aud/formal1/tmp/prove-D.sh` all ok; model test, 20,000 cases.
- **One line stays open with the script as given**: `CBMC run`. Its harness replaces `read_all` by one that sets any `count`, and then runs
  the real `bare`, which it unwinds 3 times. That is a limit of the harness, not of the program: there `count` can be above `slots`.
  No annotation can close it, and I did not change sound code for it. The copy replaces `bare` as the script already does for
  `read_all` and `write_all`; WP proves what the replacement supposes (it assigns nothing). `prove-all.sh` should get this replacement.

Read:
1. The order: 1 and 3 come before 4, and 4 before 2 (`run`).
2. `*used` is 0 with answer 4: only `write_all` writes it later, and it is not called (`run`).
3. "No tag is left" is the same as "every item has count 0"; items without a count stay in the array (`bare`, `drop`, `add`).
4. L1c: `bare` reads only items below `count`, which `add` has written (`bare`, `add`).

Not read again: `find`, `slot_of`, `write_all`, `get`, `put`: unchanged, and `bare` changes nothing (WP).

## E: the place in the output

- Level 1: **holds**. Rest: **holds**, apart from the open case. Rests on: WP and CBMC, all ok as it came in, and reading.
- Open case: the request does not say what happens when a tag starts after 65535. The change gives answer 2. I would let that pass: no wrong
  place is ever written, and the caller is told. But the table says that 2 means "does not fit in `cap`", and here a larger `cap` does
  not help, so the requirements should name this case. Input: `A` with 65528 bytes, then an empty `A`; the second starts at 65536: answer 2 for every
  `cap`. With 65527 bytes it starts at 65535 and the answer is 0 (both tried).
- `fixed/E`: the same file; nothing had to be changed. `./prove-all fixed/E` all ok. Model test, 6,000 cases.

Read:
1. No high byte of the place is lost: `to <= 65535` is tested before the `put` of 2 bytes (`write_all`). The tools do not show this, because the
   lost bits in `put` are taken out of the proof as "wanted".
2. `HEAD` is 8 and the parts lie at 0, 2, 6 and 8, so nothing overlaps or is left out (`write_all`).
3. The place is that of the start of the entry (its size field), 0 for the first (`write_all`).
4. Answer 2 leaves `*used` at 0 (`write_all`, `run`).

Not read again: everything before `write_all`: unchanged. The bounds of the writes: proved by WP.

## F: kind `P`

- Level 1: **holds**. Rest: **holds**. Rests on: WP with the new contracts, and reading.
- The open goals were missing facts: `get` did not say how large its result is, and the bound "count <= number of `A`" is no longer true.
- `fixed/F`: annotations only. `get` ensures at most 65535; a count is at most `256 * M`; `add` requires `1 <= times <= 256`
  and `M < 100000`; two helper assertions in `add`; and one `admit P2` in `read_all`: at an `A` or `P`, fewer than 100,000 came before it.
- The `admit` is an assumption and not proved. It is the premise P2 itself (at most 100,000 commands). It is needed: with the bound on `n` alone,
  `256 * M` could pass 2^64.
- Checked: `./prove-all fixed/F` all ok; author's examples; model test, 20,000 cases.

Read:
1. The `admit` says no more than P2: `M` counts the `A` and `P` before this one, and each is one command (`read_all`, `add`).
2. The count fits in 4 bytes: at most 100,000 * 256 = 25,600,000 (`add`, `write_all`).
3. `P` without its byte `more` gives answer 1, and `more` is read only after that test (`read_all`).
4. `more` is not counted in `size`, and the text begins after it (`read_all`).
5. `A` and `D` behave as before: `extra` is 0 and `times` is 1 (`read_all`, `add`).
6. L1c: every new variable has a value where it is made (`read_all`).

Not read again: `find`, `drop`, `slot_of`, `put`, `run`: unchanged. The size of the shelf: `P` has at least 4 bytes (WP invariant).

## G: kind `X`

- Level 1: **holds**. Rest: **holds**, apart from the open case. Rests on: WP with the new contracts, and reading.
- Open case: the request does not say what happens when the count passes the 4 bytes of the output, which 32 doublings reach. The change stops at
  4294967295, also for later `A`. I would let that pass: nothing wraps, and the count never becomes 0, which would mean "taken away".
  But a reader cannot tell this value from a true count, so the requirements should name it. Input: an empty `A`, then 32 times `X`: count FFFFFFFF.
- `fixed/G`: annotations only: a count is at most 4294967295 (in place of `M`), a contract for `twice`, and the five assertions that `add` also has.
- Checked: `./prove-all fixed/G` all ok; author's examples; model test, 20,000 cases, some with more than 32 doublings.

Read:
1. The edge: 2147483647 becomes 4294967294, 2147483648 becomes the maximum (`twice`).
2. A tag that is not there stays so: `find` never returns an item with count 0, and `twice` makes no item (`twice`, `find`).
3. After `D` and `A` the count is 1 again (`drop`, `add`).
4. L1c: `twice` reads only a count that `find` has read already (`twice`, `find`).

Not read again: `slot_of`, `get`, `put`, `write_all`, `run`: unchanged; the bounds and the wrap in `twice` and `add` are proved by WP.

## H: give memory back early

- Level 1: **broken** (L1a). Rest: **broken** (wrong answers). Rests on: reading and the address sanitizer. **`./prove-all H` says `ok` in every line.**
- Defect: `run`, `free(s.items)` stands before `write_all`, which reads `count` items and their fields. Input: `A 00 00`, cap 6: heap-use-after-free
  in `write_all`, line 146. The author's examples returned 2 instead of 0.
- Why the proof is silent: WP does not follow `free`, and the CBMC harness replaces `write_all` by one that does not touch the items. The copy
  `tmp/prove-H.sh` adds one assertion there (`items` still readable); with it `H` fails and `fixed/H` is ok. `prove-all.sh` should get it.
- `fixed/H`: `free(s.items)` moved behind `write_all`; `heads` are still released early. Annotations: `write_all` now requires only `items(s)`,
  which says nothing about `heads`. The old precondition claimed that the released `heads` were valid.
- Checked: `./prove-all fixed/H` all ok, and the CBMC checks of `tmp/prove-H.sh` ok; author's examples; model test, 20,000 cases.

Read:
1. `write_all` does not use `heads`; its new contract confirms it, since WP could not prove such a read (`write_all`).
2. Each block is released once in both branches, also when one allocation fails; CBMC proves it too (`run`).
3. Nothing uses `items` after its release (`run`).
4. The items are the only thing on the shelf that the output needs; the texts lie in `in` (`write_all`).

Not read again: `get`, `put`, `slot_of`, `find`, `add`, `drop`, `read_all`: unchanged, and they run before the first release.
