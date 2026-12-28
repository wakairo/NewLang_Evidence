R = {
1: "New kind `P`: like `A`, but after the 2 bytes `size` comes 1 more byte `more`, then the text. The tag is put on the shelf `more` + 1 times (its count grows by that number, or starts at it).",
2: "Give memory back early: what the output does not need is released before the output is written. The answers stay the same.",
3: "New answer 4, with `*used` 0: every command was read, and no tag is left on the shelf. (So an empty input now gives 4.) It comes before answer 2.",
4: "New kind `X`, with a size and a text like the others: doubles the count of the tag `text`. If it is not on the shelf, nothing changes.",
5: "New kind `R`, with a size and a text like the others: does the last command that was not an `R` once more. Its own text is only a remark and is not used. An `R` that comes before any other command gives answer 1.",
6: "In the output, 2 bytes come after the count: the place in the output where this tag starts (0 for the first one; high byte first). Then the text.",
7: "New kind `B`, a short form without a size: 1 byte kind, then 1 byte text. Puts the tag that consists of this byte on the shelf, like `A` with size 1.",
8: "`run` gets one more parameter, `const size_t *limit`. It is NULL, or points to a number: then at most that many bytes of `out` are used, as if `cap` were smaller. See the new `run.h`.",
}
