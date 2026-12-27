# write_table

`write_table(out, table, k)` writes the `k` numbers of `table` to `out` as the inside of a C array initialiser. It returns 0, or -1 when no memory is available or writing fails.

The caller guarantees: `table` has `k` numbers; `k` is 1 to 4096.

Today the text is, for `k` = 6:

```
    0x00000000UL, 0x77073096UL, 0xee0e612cUL, 0x990951baUL, 0x076dc419UL,
    0x706af48fUL
```

Five numbers per line, 8 lower-case hexadecimal digits each. `, ` stands between two numbers of a line, `,` and a line feed at the end of a full line. Each line starts with four spaces. The text ends with a line feed.

## The change

The caller now writes the opening brace on the same line and the rest after it. So:

- no `UL` after the numbers;
- no spaces in front of the first line; the other lines still start with four spaces;
- nothing after the last number: no comma, no space, no line feed.

For `k` = 6 the text is `0x00000000, 0x77073096, 0xee0e612c, 0x990951ba, 0x076dc419,`, a line feed, and `    0x706af48f`.
