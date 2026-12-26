#include "ext.h"
int32_t st[3];
bool log_stats(int32_t m, int32_t lo, int32_t hi) { st[0] = m; st[1] = lo; st[2] = hi; return true; }
