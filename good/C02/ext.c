#include "ext.h"
bool x_div(int32_t a, int32_t b, int32_t *q, int32_t *r) { if (b == 0) return false; *q = a / b; *r = a % b; return true; }
