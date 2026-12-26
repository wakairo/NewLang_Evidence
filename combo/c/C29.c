#include "unit.h"
#include "handle.h"
size_t drive(const uint8_t *s, size_t n, uint8_t x) {
    (void)s; (void)n; (void)x;
    uint32_t b[4] = {0, 0, 0, 0};
    size_t ok = histogram(s, n, b);
    return ok * 10000 + b[0] * 1000 + b[1] * 100 + b[2] * 10 + b[3];
}
