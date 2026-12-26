#include "gzguts.h"
static inline void clear_errno(void) { errno = 0; }
static inline int errno_is_again(void) { return errno == EAGAIN || errno == EWOULDBLOCK; }
static inline void gz_error_errno(gz_state *s) { gz_error(s, Z_ERRNO, zstrerror()); }
#include <stdbool.h>
#include <stdint.h>
#include <stddef.h>
_Static_assert(_Generic((((gz_state *)0)->fd), int32_t: 1, default: 0), "gz_state.fd is not i32");
static inline int32_t gz_fd(const gz_state *s) { return s->fd; }
_Static_assert(_Generic((((gz_state *)0)->again), int32_t: 1, default: 0), "gz_state.again is not i32");
static inline void gz_set_again(gz_state *s, int32_t v) { s->again = v; }
_Static_assert(_Generic((((gz_state *)0)->eof), int32_t: 1, default: 0), "gz_state.eof is not i32");
static inline void gz_set_eof(gz_state *s, int32_t v) { s->eof = v; }
