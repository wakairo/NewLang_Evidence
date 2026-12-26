#include "ext.h"
size_t sink_write(struct sink *s, const uint8_t *p, size_t n) { size_t k = n < s->cap ? n : s->cap; for (size_t i = 0; i < k; i++) s->b[i] = p[i]; s->n = k; return k; }
