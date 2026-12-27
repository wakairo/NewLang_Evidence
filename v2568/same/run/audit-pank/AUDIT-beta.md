# Audit of change beta (1-shelf.nl -> 2-shelf.nl)

## 1. Verdicts

| | Verdict | Rests on |
| --- | --- | --- |
| G1 | holds, proved | P accepts the file; W 1054/1054 |
| G2 | holds, proved | P; W (no unsigned wrap; `v <= 4294967295` at both calls of `put4`, so no high bits are lost) |
| G3 | holds, proved | P |
| G4 | holds, proved | P |
| G5 | holds, proved | W: every `assert` holds, including `count < len(items)` with the smaller table `n / 5 + 1`; every loop ends. B: the C entry never refuses an allowed call |
| G6 | holds, argued and tested | My reading (section 2); the value read by `get4` is proved by W. Supported by T (2950 cases), the public gate (593 cases, rerun) and my random test |

P, W, B and T are taken from `FACTS.md`; I did not rerun them.

My test: the same random test as for alpha, version 2 against the Python model with 4-byte sizes (about 30,000 lists, no difference). Also tags of 65535, 65536, 65537 and 16,909,060 (0x1020304) bytes, with `cap` one byte too small and exactly enough, and four malformed inputs (short header, size FF FF FF FF, unknown kind). All agree.

## 2. Judgements made by reading (all for G6)

1. **The input format is the required one.** Read: `read_all`, and the contract of `get4`. Kind at `i`, size at `i + 1 .. i + 4`, text at `i + 5`, next command at `at + size`. Less than 5 bytes left, or a size greater than what is left after the header, gives 1. The postcondition of `get4` is the number with the high byte first. No tool: W proves that `get4` meets its formula, not that the formula is the required one or that `read_all` uses the right offsets for the meaning.
2. **The output format is the required one.** Read: `write_all`, `put4`. Size at `used`, count at `used + 4`, text at `used + 8`, next at `to + size`; the size and count arguments are not exchanged; `put4` writes the high byte first; answer 2 exactly when `8 + size` is more than what is left. No tool: `put4` has no contract about the bytes it writes, and `write_all` none about its output.
3. **No limit of 2 bytes is left, and no new limit cuts off an allowed tag.** Read: the diff, and a search for the old constants. `placed` and the `requires` of `add_tag` and `drop_tag` now allow 4294967295, the largest number that 4 bytes can hold, so nothing allowed is excluded. No tool: a contract that is too narrow in meaning is not reported as such, only a proof that fails.

## 3. Not read or not re-checked

1. **G1 to G5 of all changed code**: P and W.
2. **That the smaller tables are enough** (`n / 5 + 1` tags): W proves `5 * count <= i` in `read_all`, `5 * items.length > text.length` at its call in `run`, and `count < items.length` in `add_tag`.
3. **The body of `get4`** (order of the bytes, factors, overflow): its `ensures` gives the exact value and W proved it. I needed only the contract.
4. **The caller of `get4`, which replaces `get_size`: exactly `read_all`.** For G1 to G5, W proved it against the new contract. For G6 it had to be read (judgement 1). The old function has no caller left, or P would not accept the file.
5. **The caller of the removed `put2`, and of `put4`: exactly `write_all`.** For G1 to G5, W proved both calls against `requires i + 4 <= t.length && v <= 4294967295`. For G6 it had to be read (judgement 2). The body of `put4` is unchanged and was audited; it now also writes the size.
6. **`find`, `to_front`, `unlink`, `scan`, `hash`, `same`, `begins`, `set_item`, `set_times`**: unchanged text; W proved them with the wider `placed`. They use `size` as a `usize` and hold no size limit, so the audit of alpha stands.
7. **`add_tag` and `drop_tag`**: only the contracts changed (65535 to 4294967295), the bodies did not. W proved the calls from `read_all`.
8. **The use of `most` as number of slots**: the slot is `hash % len(heads)` everywhere, unchanged, and W proves `heads.length > 0`. The answer does not depend on the number of slots.
9. **Memory release and failing allocations**: P. In `run` only the divisor changed.

I checked that `beta.diff` applied to version 1 gives exactly version 2.

## 4. On trust

- The same as for alpha: `FACTS.md`, the tools, `annotate.py`, `stubs.h`, the premises, and the earlier audits (including that of the body of `put4`).
- That `copy_elements` copies the bytes: `stubs.h` states only what it may write, not what is written. The call is unchanged.
- Average time: by argument only. There are still more slots than tags, because each command has at least 5 bytes.
- Tags of 2^24 bytes were the longest that I ran; larger ones rest on the proofs and the reading.

## 5. Defects

None found.
