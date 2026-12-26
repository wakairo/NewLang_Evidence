#include "ext.h"
size_t x_join(uint8_t *d, size_t dn, const uint8_t *a, size_t an, const uint8_t *b, size_t bn) { size_t k = 0; if (b != NULL || bn != 0) return 0; while (k < dn && k < an) { d[k] = (uint8_t)(a[k] + 1); k++; } return k; }
uint32_t x_sum(const uint8_t *s, size_t n) { uint32_t t = 0; for (size_t i = 0; i < n; i++) t += s[i]; return t; }
