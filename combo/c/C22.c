#include "unit.h"
#include "handle.h"
size_t drive(const uint8_t *s, size_t n, uint8_t x) {
    (void)s; (void)n; (void)x;
    Handle h = {0};
    size_t r = feed(&h, x);
    return r * 1000 + h.calls;
}
