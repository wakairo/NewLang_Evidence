/* What gzread.c lends to load.nl. */
#include "gzguts.h"

static inline int gz_fd(const gz_state *state) { return state->fd; }
static inline void gz_start(gz_state *state) { state->again = 0; errno = 0; }
static inline void gz_at_end(gz_state *state) { state->eof = 1; }
static inline void gz_failed(gz_state *state) { gz_error(state, Z_ERRNO, zstrerror()); }
static inline int gz_would_block(gz_state *state) {
    if (errno != EAGAIN && errno != EWOULDBLOCK)
        return 0;
    state->again = 1;
    return 1;
}
