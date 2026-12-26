#include "ext.h"
void x_clear(uint8_t *s, size_t n) { for (size_t i = 0; i < n; i++) s[i] = 0; }
uint32_t x_sum(const uint8_t *s, size_t n) { uint32_t t = 0; for (size_t i = 0; i < n; i++) t += s[i]; return t; }
