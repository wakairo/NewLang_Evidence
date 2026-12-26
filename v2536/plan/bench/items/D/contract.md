# quote

`quote(s)` returns a newly allocated C string: `s`, made safe for use between double quotes in a header line. The caller frees it.

- Each `"` and each `\` gets a `\` in front of it.
- All other bytes are copied as they are.
- It returns NULL when the result would be longer than 2047 bytes (not counting the final 0), or when no memory is available. Nothing is leaked in that case.

`s` is a C string and is never NULL.

## The change

Bytes that are not printable ASCII must no longer be copied: every byte below 32 and every byte above 126 is written as `%` and two lower-case hexadecimal digits, for example `%0a` for a line feed and `%ff` for byte 255. Everything above still holds; the limit of 2047 applies to the new result.
