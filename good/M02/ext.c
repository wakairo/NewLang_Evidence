#include "ext.h"
int32_t x_fill(uint8_t *s, size_t n, uint8_t k) { if (k == 0) return -5; for (size_t i = 0; i < n; i++) s[i] = k; return 0; }
uint32_t x_sum(const uint8_t *s, size_t n) { uint32_t t = 0; for (size_t i = 0; i < n; i++) t += s[i]; return t; }
