#include "ext.h"
size_t src_read(struct src *s, uint8_t *to, size_t n) { size_t k = 0; while (k < n && s->at < s->n) to[k++] = s->p[s->at++]; return k; }
