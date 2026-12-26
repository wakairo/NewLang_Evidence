# send_more

`Sender { first, second, on_second, at, max_speed }` owns the data to send: `first`, then `second`. `on_second` says which part is being sent, `at` how many bytes of that part are already sent. An empty `second` means that nothing follows.

`send_more(s, to) -> usize` copies the next bytes of the data to send into `to` and returns how many it copied.

- It returns 0 if nothing is left, or if `to` is empty.
- One call hands out bytes of one part only. When the last byte of `first` has been handed out, `second` becomes the part being sent and `at` becomes 0.
- Otherwise `at` moves forward by the number of bytes copied.
- As long as something is left and `to` is not empty, it copies as many bytes as the rules allow.

`close_sender(s)` releases both parts. Both stay allocated until then.

The caller guarantees: `to` does not overlap the data that the sender owns; a new sender has `on_second` false and `at` 0; `first` is empty only if `second` is empty too.

Today `max_speed` is ignored.

## The change

Honour `max_speed`: when it is not 0, no call hands out more than `max_speed` bytes. Everything above still holds.
