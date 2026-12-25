#include <stdint.h>
#include <stdbool.h>
#include <stddef.h>
bool mix4(const uint32_t *a, const uint64_t *b, const uint16_t *c, size_t c_len, uint64_t *out)
{ (void)c; if (c_len > 2) { if (*a == 1) *out = *b; else *out = 3; return true; } return false; }
