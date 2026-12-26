#include "ext.h"
int32_t x_desc(const uint16_t *s, size_t n) { if (!s) return n == 0 ? -1 : -100; if ((uintptr_t)s % _Alignof(uint16_t)) return -101; if (n == 0) return -2; int32_t t = 0; for (size_t i = 0; i < n; i++) t += s[i]; return t; }
int32_t x_desc_some(const uint16_t *s, size_t n) { return s ? x_desc(s, n) : -102; }
