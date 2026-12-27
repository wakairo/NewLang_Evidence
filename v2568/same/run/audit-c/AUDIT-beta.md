# Audit of change beta (`1-shelf.c` -> `2-shelf.c`)

W, B, T are the tools of `FACTS.md`; I did not repeat them in full. I ran: a diff of both files without comments; `./gate 2-shelf.c 2` (593 cases, PASS); my own comparison with an independent model of the requirements, under ASan and UBSan (1,441,852 inputs, no difference); tags of 9 sizes from 255 to 16,909,060 bytes, with exact and too small `cap`; CBMC on `put` followed by `get`, for every size and count of 32 bits (successful); W once more with smoke tests (3 s per goal).

## 1. Verdict

| | Verdict | Level and what it rests on |
| --- | --- | --- |
| G1 | holds | proved: W. Validity of the two arrays: B, plus premise P4 |
| G2 | holds | proved: W with the unsigned-wrap checks; the casts in `put` lose nothing by its contract (W; and my CBMC run) |
| G3 | holds | argued: judgement 4. No tool checks it for every input |
| G4 | holds | proved by B on `run` with `read_all` and `write_all` replaced, plus judgement 5 |
| G5 | holds | proved: W (a variant for every loop). No `assert`, trap or recursion in the C code |
| G6 | holds | answers 0, 1, 2: proved by W against the contract of `run`, plus judgements 1 to 3. Answer 3: argued, unchanged from before. Average time and memory: argued, judgement 6 |

The 15 open goals of W are parts of the 7 `calloc`/`free` ones that B covers.

## 2. What I had to judge by reading

1. **The specification reads the new input format.** `four` is 4 bytes, high byte first; `size_at(p) = four(p + 1)`; `pos` steps by 5 + size; `same` and `good` start the text at `pos + 5`. `kind`, `ok`, `times`, `owner` are unchanged. Read: these definitions. If the specification and the code had the same mistake, W would still pass.
2. **The specification describes the new output format.** `written`: size as `four` at `o`, count as `four` at `o + 4`, text from `o + 8`; `room` adds 8 + size. `copied`, new here, says out[x] is in[x - to + from], so it replaces the old formula for the text correctly. Read: `written`, `copied`, `room`, `outputs`, the contract of `run`. Same reason.
3. **W does not prove from something false.** No axiom was added; the new facts (`stays_on`, `copied_from`, `four_range`) are lemmas that W proves; the one `admit` is unchanged and is P4; B shows the contracts of `new_items` and `new_heads` for this version. Read: the added annotations in the diff. The smoke tests support this: the only dead code found is the known branch in `unlink` (line 194).
4. **Only values that were written are read (G3).** `get` reads 4 bytes of `in`, inside `n` by W and initialized by P1. No new local variable. Read: `get`, `put`, the C lines of the diff. W does not model initialization.
5. **B may still replace `read_all` and `write_all` (G4).** The new `get`, `put`, `copy` neither allocate nor release. Read: these three functions; a search for `alloc`/`free` over the file for the rest. B did not see the real bodies.
6. **Time and memory stay proportional to m + b.** The table has n/5 + 1 places, still more than there are commands, and `slot_of`, `equal`, `copy` take at most one step per byte. The loop of `hash_lemma` now runs to 2^32 - 1, but it is ghost code and never runs. Read: `run`, `read_all`, `slot_of`, `equal`, `copy`, `hash_lemma`. No tool counts steps.

## 3. What I did not have to read or re-check

1. **C code of `more`, `link`, `unlink`, `fill`, `slot_of`, `equal`, `find`, `step`, `new_items`, `new_heads`, `run`, as far as correctness goes.** Identical without comments. So change alpha is still in place. `run` still changes its behaviour, through `HEAD`, which is 5 now.
2. **Callers of the replaced bodies.** `get`, `put` and `copy` are `static`; `get` is called only in `read_all`, `put` and `copy` only in `write_all`. `get` and `put` have new parameters *and* new contracts, so their callers could not be skipped because of an unchanged contract; W proved both callers again. `copy` has the same C code and the same `requires` and `assigns`; its `ensures` is the old one under the name `copied`. The caller further up (`run`) needs only the contracts of `read_all` and `write_all`, against which W proved `run` again.
3. **Every other place where 2, 3, 6 or 65535 had to become 4, 5, 8 or 2^32 - 1.** In the C code they come from `SIZE` and `HEAD`. A forgotten one in an internal contract would make a proof fail; one in the specification is covered by judgements 1 and 2.
4. **Bounds and wrap with long sizes** (`i + HEAD + size`, `cap - to - SIZE - COUNT`, `h * 33`). W proved them for every size up to 2^32 - 1 and `n`, `cap` up to 2^62.
5. **The arithmetic of `get` and `put`.** W proved both contracts; `four` fixes the byte order.
6. **The chains, `rank` and `clock`, and the proof steps added in `step` and `write_all`.** W proved them.
7. **Allocation with the new table size, and release.** B was run on this version.
8. **Answer 3, the meaning of `times` and `owner` (count, order, put back).** Not touched by the change, and judged right before.

## 4. What stays on trust

- `FACTS.md` is right. In my own run with 3 s per goal, 15 goals outside `calloc`/`free` ran out of time. That they are proved rests on `FACTS.md`; the two in `put` I also checked with CBMC.
- `FACTS.md` gives 2950 passed cases for T and does not say how many were run.
- Frama-C/WP and its Typed memory model, the three provers, CBMC, the compiler, the C library.
- P1 to P4, and the audits of versions 0 and 1.

## 5. Defects

None found. Remark, not a defect: the change also reshapes code that did not need it (`get` and `put` take an index now, `copy` moved up, braces added), which makes the diff longer to audit.
