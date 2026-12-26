#include "unit.h"
#include "port.h"
int write_table(FILE *out, const uint32_t *table, int k) { static uint8_t b[4096 * 18]; size_t n = t_table(b, sizeof b, table, (size_t)k); return n && fwrite(b, 1, n, out) == n ? 0 : -1; }
