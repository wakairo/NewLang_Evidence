#include "ext.h"
static int32_t k;
int32_t x_next(void) { return ++k; }
int32_t x_pair(int32_t a, int32_t b) { return a * 10 + b; }
