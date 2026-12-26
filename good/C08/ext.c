#include "ext.h"
void x_rotn(uint8_t *a, size_t n) { if (n == 0) return; uint8_t f = a[0]; for (size_t i = 1; i < n; i++) a[i - 1] = a[i]; a[n - 1] = f; }
void x_rot(uint8_t *a) { x_rotn(a, 4); }
