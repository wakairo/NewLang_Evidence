# Level 1: what has to be guaranteed (the same for both languages)

For every input that the premises allow:

- L1a. No read or write outside an object, and none of an object that was released.
- L1b. No signed overflow, no division by zero, no shift out of range; no unsigned wrap and no lost high bits in a conversion, unless the comment at that place says that it is wanted (the hash may wrap).
- L1c. No use of a value that was never written.
- L1d. Everything that was allocated is released exactly once, on every path, also when an allocation fails.

Not part of level 1: that the answer is right, that the program does not stop by a failed `assert`, and that it ends. (If you notice such a thing, it is worth a line, but in its own place.)

Premises (the caller guarantees them; they need no check):

- P1. What `run.h` says about the pointers.
- P2. `n` and `cap` are at most 2^62. There are at most 100,000 commands.
- P3. 64-bit machine; `size_t` / `usize` has 64 bits.
- P4. An allocation returns NULL (None) or fresh memory of the size asked for.

Nothing else is guaranteed: the bytes of `in` are arbitrary.
