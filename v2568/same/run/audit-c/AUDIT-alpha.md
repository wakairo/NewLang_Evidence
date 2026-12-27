# Audit of change alpha (`0-shelf.c` -> `1-shelf.c`)

W, B, T are the tools of `FACTS.md`; I did not repeat them in full. I ran: a diff of both files without comments; `./gate 1-shelf.c 1` (606 cases, PASS); my own comparison with an independent model of the requirements, under ASan and UBSan (1,403,086 inputs: every sequence of up to 6 commands over 5 texts, truncated and damaged inputs, every small `cap`, random longer runs; no difference); W once more with smoke tests (5 s per goal).

## 1. Verdict

| | Verdict | Level and what it rests on |
| --- | --- | --- |
| G1 | holds | proved: W (all bounds in `find`, `unlink`, `write_all`). Validity of the two arrays: B, plus premise P4 |
| G2 | holds | proved: W with the unsigned-wrap checks |
| G3 | holds | argued: judgement 3. No tool checks it for every input |
| G4 | holds | proved by B on `run` with `read_all` and `write_all` replaced, plus judgement 4 |
| G5 | holds | proved: W (a variant for every loop). No `assert`, trap or recursion in the C code |
| G6 | holds | answers 0, 1, 2: proved by W against the contract of `run`, plus judgements 1 and 2. Answer 3: argued, unchanged from before. Average time: argued, judgement 6 |

The open assertions of version 0 in `unlink` and `write_all` are gone. The 7 open goals of W are the `calloc`/`free` ones that B covers.

## 2. What I had to judge by reading

1. **The contract of `run` still means the same.** Its text is unchanged, but it uses `output`, whose definition was changed to `outputs(in, out, m, m)`. Unfolded, that is the old definition. `size_at`, `pos`, `size`, `kind`, `same`, `good`, `ok`, `times`, `owner`, `room`, `written` have no changed line. Read: those definitions and the contract of `run`. A prover takes a definition as given.
2. **W does not prove from something false.** There is no axiom, only lemmas, and W proves those. The one `admit` says that the two new arrays are separate from each other and from the caller's memory, which is P4. The contracts of `new_items` and `new_heads`, open in W, are shown by B. All of this is true in each real run, so it cannot be contradictory there. Read: `run`, `new_items`, `new_heads`, the list of lemmas. The smoke tests support this and do not prove it: the only dead code found is the branch `if (f.before)` in `unlink` (line 162), which is dead on purpose now (see 5).
3. **The new body reads only values that were written (G3).** `next` and `first` have initializers; the links read come from `calloc` or later stores. Read: `find`. W says itself that it does not model initialization.
4. **B may still replace `read_all` and `write_all` (G4).** B did not see their real bodies. Nothing below them allocates or frees, and they get the pointers by value, so they cannot change `items` and `heads` in `run`. Read: new body of `find`, which calls only `equal`; a search for `alloc`/`free` over the file for the rest.
5. **The contract of `find` says what `ALPHA.md` promises.** `at`, `size`, `slot`, `times` of items 0 .. k-1 are kept, `chains` holds again (every tag on the shelf can be found), and the result is the tag with the same bytes, or 0 when there is none. The `assigns` clause is wider than the promise (whole items up to `slots`); the body writes only two `next` fields and one head. Read: `find`, `kept`, and the five parts of `chains`. No tool compares the contract with the English text.
6. **The average time stays proportional to m + b.** The move adds a constant number of steps, only to a search that found something, and changes neither the length nor the members of a chain. Read: `find`. No tool counts steps.

## 3. What I did not read or re-check

1. **C code of all functions except `find`.** Without comments, the two files differ only in `find`: two `const` removed from its parameters, and the block after the loop.
2. **The callers of `find`: `step` directly; `read_all` and `run` through it.** Their C code is unchanged, but that alone would not do: the contract of `find` was *not* kept. It used to assign nothing; now it writes to `items` and `heads`. What allows the skip is that W proved `step` again against the new contract, and `read_all` and `run` above it. `find` is `static`, and `step` holds the only call.
3. **`unlink`, `link`, `more`, `fill` with the new contracts** (`rank`, `clock`, `before == 0`). W proves each body, and proves each `requires` at the call in `step`. These contracts are internal, so a wrong one could only make a proof fail, not make the contract of `run` wrong.
4. **The proof that the move keeps the chains correct** (`before_move`, `move`, all lemmas and assertions). W proved them.
5. **The order of the three stores in `find`, and the case where the tag found is directly behind the first one.** W proves the end state for every case.
6. **The rewritten proof steps in `write_all`.** Its C code and contract text are unchanged and W proves it, now with no open assertion.
7. **Ghost code** (`rank`, `clock`, `hash_lemma`). It stands in comments, so the compiler does not see it, and Frama-C rejects ghost code that changes real state.
8. **`run`, `new_items`, `new_heads`: allocation, overflow of the size, release.** Unchanged text; B was run on this version.
9. **Answer 3, and that the old specification matches the requirements.** Unchanged and judged right before; `TASK.md` lets me assume that.

## 4. What stays on trust

- `FACTS.md` is right. In my own run with 5 s per goal, 9 goals outside `calloc`/`free` ran out of time, one lemma (`move_nexts_ok`) among them. That they are proved rests on `FACTS.md`.
- Frama-C/WP and its Typed memory model, the three provers, CBMC, the compiler, the C library.
- P1 to P4, and the audit of version 0.

## 5. Defects

None found. Two remarks, not defects:

- `ALPHA.md` says that the parameters of `find` do not change; two `const` had to go, because `find` now writes there.
- `if (f.before)` in `unlink` can no longer be true. The branch stays because nothing outside `find` was to change, but its contract was narrowed: the branch is no longer proved correct for a future `find` that returns a `before`.
