#include <stdint.h>
#include <ctype.h>
#define hdr_m(p) (((p)[0] << 8) | (p)[1])
static inline int hdr_f(const uint8_t *p) { return hdr_m(p); }
