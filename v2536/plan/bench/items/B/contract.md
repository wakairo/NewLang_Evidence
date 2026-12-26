# send_more

`send_more(s, buffer, size)` copies the next bytes of the data to send into `buffer`, which has room for `size` bytes, and returns how many it copied.

- It returns 0 if nothing is left (`now.left == 0`), or if `size` is 0.
- One call hands out bytes of one part only. When the last byte of `now` has been handed out and `next.left` is not 0, `next` becomes `now` and `next.left` becomes 0.
- Otherwise `now.data` and `now.left` move forward by the number of bytes copied.
- As long as something is left and `size` is not 0, it copies as many bytes as the rules allow.

The caller guarantees: `buffer` has room for `size` bytes; `data` has `left` readable bytes when `left` is not 0; `left` and `max_speed` are never negative; the buffer and the data do not overlap.

Today `max_speed` is ignored.

## The change

Honour `max_speed`: when it is not 0, no call hands out more than `max_speed` bytes. Everything above still holds.
