#include <stddef.h>
#include <stdint.h>
/* `in` and `out` are not NULL, also when `n` or `cap` is 0. `out` is initialized memory. `in`, `out` and `*used` do not overlap.
   The bytes of `out` from `*used` up to `cap` must be the same as before the call. */
int run(const uint8_t *in, size_t n, uint8_t *out, size_t cap, size_t *used);
