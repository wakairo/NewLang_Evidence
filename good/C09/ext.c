#include "ext.h"
size_t x_neg(int16_t *s, size_t n) { for (size_t i = 0; i < n; i++) s[i] = (int16_t)-s[i]; return n; }
