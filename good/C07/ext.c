#include "ext.h"
int32_t x_box_add(struct x_box *b, int32_t v) { b->v += v; b->calls++; return b->v; }
int32_t x_box_get(const struct x_box *b) { return b->v * 10 + b->calls; }
void store(struct x_box *b, int32_t v) { b->v = v; }
int32_t x_same(const struct x_box *a, const struct x_box *b) { return a == b ? 1 : 2; }
int32_t x_into(struct x_box *a, const struct x_box *b) { a->v += b->v; return a->v; }
