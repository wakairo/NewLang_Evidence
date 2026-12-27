# Audit of change alpha (0-shelf.nl -> 1-shelf.nl)

## 1. Verdicts

| | Verdict | Rests on |
| --- | --- | --- |
| G1 | holds, proved | P accepts the file (no `unchecked`); W 1052/1052 |
| G2 | holds, proved | P; W (no unsigned wrap) |
| G3 | holds, proved | P |
| G4 | holds, proved | P |
| G5 | holds, proved | W: every `assert` holds, every loop has a variant (`count - steps` in `find`, `count - i` in `scan`). B: the C entry never refuses an allowed call |
| G6 | holds, argued and tested | My reading (section 2). No tool proves it. Supported by T (3003 cases), the public gate (606 cases, rerun) and my random test below |

P, W, B and T are taken from `FACTS.md`; I did not rerun them.

My test (in `tmp/`): random command lists, versions 0 and 1 each compared with an independent Python model of REQUIREMENTS-0 + REQUIREMENTS-1. One third of the lists had all tags forced into one or two chains. No difference in 60,000 lists (stages 1 and 2 mixed; about half are stage 1). `scan` was replaced by `abort()` and was never reached. A shorter run of 3,000 lists with coverage reached `to_front` 3,680 times. This is evidence, not proof.

## 2. Judgements made by reading (all for G6)

The invariant I used, I: for every slot, the list from `heads[slot]` ends at 0, has no tag twice, and holds every live tag (`times > 0`) whose hash gives that slot. Two live tags are never equal. Version 0 needed it too, so I take it as true before the change.

1. **`to_front` keeps the list whole.** Read: `to_front`, `unlink`. With `prev > 0` the list is `H .. prev, cur, next ..`. `unlink` makes it `H .. prev, next ..`; the head is read after that, so `first = H`, and H is not `cur`. Then `cur.next = H` and the head is `cur`. The same tags remain, once each, with no ring. No tool: `linked` and `headed` only bound the numbers; a lost tag or a ring would satisfy them.
2. **The arguments are the true neighbours when `find` calls `to_front` and `unlink`.** Read: `find`. `prev` is the last live tag passed and stays the same when a dead tag is unlinked, so `prev.next == cur` always; `prev == 0` exactly when `cur` is the head. `next` was read from `cur` in the same round, before any write. No tool: the contracts accept any numbers up to `count`; a swap of `prev`, `cur` and `next` would mostly still pass.
3. **`find` gives the right result in the main loop.** Read: `find`. It returns `cur` only for a tag with `times > 0`, equal size and equal bytes, and 0 only at the end of the list. By I, 0 then means that there is no such tag. No move happens when `prev == 0`, where `cur` is already first. No tool: the contract says only `\result <= count`.
4. **The new exit `steps >= count` cannot give a wrong answer.** Read: `find`, `scan`. Each round visits another tag of a list without repeats, so after `count` rounds `cur` is 0, and that test comes first. Even if the exit were taken, `scan` tests every tag for live, equal size and equal bytes, and returns the only match or 0. No tool: W proves that the loop ends, not that this branch is dead or that `scan` agrees with `find`.
5. **The contracts that changed still mean what they are used for.** Read: the predicates `linked` and `kept`, and the contract of `unlink`. `linked` became weaker (`next <= count` instead of `next <= k`), which is necessary because links may now go up. It was the old reason why walks end; that reason is now `steps`, and `find` has the only loop that follows links. `kept` really says that `at`, `size` and `times` are equal for all of `items`. No tool: W does not judge what a contract means.

## 3. Not read or not re-checked

1. **G1 to G5 of all new code** (bounds, `cur - 1`, `steps + 1`, asserts, endings): P and W.
2. **The callers of `find`, which are exactly `add_tag` and `drop_tag`, for G1 to G5.** Their bodies are unchanged (diff), and W proved them again against the new contract of `find`.
3. **The same two callers, for G6.** What they rely on is unchanged: the right number or 0, I, and `at`, `size`, `times`, `count` untouched. The first two are judgements 1 to 4; the last is `ensures kept{Pre,Post}` over the whole array, proved by W, and `count` is passed by value. The old `find` could already change `heads[slot]` and `next` by unlinking, so a caller could not rely on old links before either. W does not prove the callers right for G6. I did glance at them: `add_tag` reads `heads[slot]` after `find`, and both compute the slot in the same way.
4. **`read_all`, `write_all` and `run`** (indirect callers, or none): unchanged text. The output uses only the order, `at`, `size` and `times`, and never the links; `kept` says that `find` does not change those.
5. **That `find`, `to_front` and `unlink` do not write to other fields or memory**: `kept` and `assigns` (W). `text` and `t` are `span<read,...>`, so they cannot be written through (language).
6. **That `scan` changes nothing**, although it receives a writable span: `assigns \nothing` (W).
7. **`hash`, `same`, `begins`, `set_item`, `set_times`, `get_size`, `put2`, `put4`**: unchanged text, audited before; none depends on links or their order. The body of `unlink` is also unchanged; I read it only for judgement 1.
8. **Memory release and failing allocations**: `run` is unchanged, and P proves release on every path.

I checked that `alpha.diff` applied to version 0 gives exactly version 1, so nothing else changed.

## 4. On trust

- `FACTS.md`; soundness of the Pank compiler, Frama-C/WP and its provers, CBMC and the C compiler.
- `annotate.py` and the contracts in `stubs.h` (`calloc`, `free`, copy), and the Typed+Cast memory model.
- The premises P1 to P4, and that the audit of version 0 was right, including I.
- Average time is not covered by a tool. By argument: a move is a constant amount of work per call, and the tags in each list are the same as before, so the bound per list length does not change.

## 5. Defects

None found; no input gives a wrong answer.

Remark, not a defect of G1 to G6: `ALPHA.md` says "inside one function only". The change also adds two functions (`to_front`, `scan`) and changes the contract of `unlink` and the predicate `linked`. No existing function body other than that of `find` changed.
