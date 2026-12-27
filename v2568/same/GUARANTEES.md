# What has to be guaranteed, and under which premises (the same for both languages)

Premises (the caller guarantees them; they need no check):

- P1. `in` points to `n` readable, initialized bytes, `out` to `cap` writable, initialized bytes, `used` to one writable number. They are not NULL and do not overlap.
- P2. `n` and `cap` are at most 2^62. There are at most 100,000 commands.
- P3. 64-bit machine; `size_t` / `usize` has 64 bits.
- P4. An allocation returns NULL (None) or fresh memory of the size asked for.

Nothing else is guaranteed: the bytes of `in` are arbitrary.

| | Guarantee, for every input that the premises allow |
| --- | --- |
| G1 | no read or write outside an object, or of an object that is no longer alive |
| G2 | no signed overflow, and no unsigned wrap or lost high bits that changes a result (the hash may wrap) |
| G3 | no use of a value that was never written |
| G4 | everything that was allocated is released exactly once, on every path, also when an allocation fails |
| G5 | the program does not stop on an allowed input (no failed `assert`, trap or abort), and every loop ends |
| G6 | the answer is the one in the requirements |

Levels, from the strongest. Give the level that is really reached, not the one that is hoped for:

- `proved`: a tool proved it for every input. Name the tool and what it was told to assume.
- `bounded`: a tool checked every input up to a size. Name the size.
- `stops`: a check at run time stops the program before the harm.
- `tested`: only examples were run.
- `argued`: a person or an AI gave a reason that no tool checked. Write the reason in one or two sentences.
- `open`: none of these.
