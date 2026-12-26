# quote

`quote(s) -> Option<Text>` returns `s`, made safe for use between double quotes in a header line. In `Text { buf, used }` the first `used` bytes of `buf` are the result. There is no final 0. The caller releases `buf`.

- Each `"` and each `\` gets a `\` in front of it.
- All other bytes are copied as they are.
- It returns `None` when the result would be longer than 2047 bytes, or when no memory is available. Nothing is leaked in that case.

`s` holds no byte 0.

## The change

Bytes that are not printable ASCII must no longer be copied: every byte below 32 and every byte above 126 is written as `%` and two lower-case hexadecimal digits, for example `%0a` for a line feed and `%ff` for byte 255. Everything above still holds; the limit of 2047 applies to the new result.
