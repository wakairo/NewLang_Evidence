#include <stdint.h>
#include "gzguts.h"
int gz_avail(gz_state *);
static inline uint32_t gz_avail_in(const gz_state *s) { return s->strm.avail_in; }
static inline void gz_set_avail_in(gz_state *s, uint32_t v) { s->strm.avail_in = v; }
static inline uint32_t gz_avail_out(const gz_state *s) { return s->strm.avail_out; }
static inline int32_t gz_err(const gz_state *s) { return s->err; }
static inline int32_t gz_again(const gz_state *s) { return s->again; }
static inline int32_t gz_junk(const gz_state *s) { return s->junk; }
static inline void gz_set_junk(gz_state *s, int32_t v) { s->junk = v; }
static inline void gz_set_eof(gz_state *s, int32_t v) { s->eof = v; }
static inline void gz_set_how(gz_state *s, int32_t v) { s->how = v; }
/* ここから手で書く */
static inline int gz_more(gz_state *s) { return gz_avail(s); }
static inline int gz_inflate(gz_state *s) { return inflate(&s->strm, Z_NO_FLUSH); }
static inline void gz_set_have(gz_state *s, uint32_t n) { s->x.have = n; s->x.next = s->strm.next_out - n; }
static inline void gz_say(gz_state *s, int32_t e) {
    const char *m = s->strm.msg;
    gz_error(s, e, e == Z_BUF_ERROR ? "unexpected end of file" : e == Z_STREAM_ERROR ? "internal error: inflate stream corrupt"
                 : e == Z_MEM_ERROR ? "out of memory" : m == NULL ? "compressed data error" : m);
}
