#include "ext.h"
void x_flip(bool *s, size_t n) { for (size_t i = 0; i < n; i++) s[i] = !s[i]; }
void x_mask(uint8_t *s, size_t n, uint8_t v) { for (size_t i = 0; i < n; i++) s[i] &= v; }
uint32_t x_add(uint32_t *s, size_t n, uint32_t v) { uint32_t t = 0; for (size_t i = 0; i < n; i++) { s[i] += v; t += s[i]; } return t; }
