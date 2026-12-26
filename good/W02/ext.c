#include "ext.h"
int32_t port_write(port_t *p, const uint8_t *s, size_t n) {
  if (p->dead) return 42;
  if (p->busy > 0) { p->busy--; return 1; }
  p->n = n;
  for (size_t i = 0; i < n && i < 8; i++) p->last[i] = s[i];
  return 0;
}
