#include <stddef.h>
#include <stdint.h>
/* `in` and `out` are not NULL, also when `n` or `cap` is 0. `out` is initialized memory. `in`, `out` and `*used` do not overlap.
   At most `cap` bytes of `out` are written. After any answer other than the documented ones for `*used`, what is in `out` does not matter. */
/* `limit` is NULL, or points to a number: then at most that many bytes of `out` are used, as if `cap` were smaller. */
int run(const uint8_t *in, size_t n, uint8_t *out, size_t cap, size_t *used, const size_t *limit);
