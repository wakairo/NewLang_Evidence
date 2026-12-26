#include "ext.h"
static int32_t c;
bool x_probe(void) { return c++ % 2 == 0; }
int32_t x_count(void) { return c; }
