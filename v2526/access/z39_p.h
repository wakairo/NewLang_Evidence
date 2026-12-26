#include "deflate.h"
static inline void ds_put_byte(deflate_state *s, unsigned char c) { put_byte(s, c); }
#include <stdbool.h>
#include <stdint.h>
#include <stddef.h>
_Static_assert(_Generic((((deflate_state *)0)->bi_valid), int32_t: 1, default: 0), "deflate_state.bi_valid is not i32");
static inline int32_t ds_bi_valid(const deflate_state *s) { return s->bi_valid; }
static inline void ds_set_bi_valid(deflate_state *s, int32_t v) { s->bi_valid = v; }
_Static_assert(_Generic((((deflate_state *)0)->bi_buf), uint16_t: 1, default: 0), "deflate_state.bi_buf is not u16");
static inline uint16_t ds_bi_buf(const deflate_state *s) { return s->bi_buf; }
static inline void ds_set_bi_buf(deflate_state *s, uint16_t v) { s->bi_buf = v; }
