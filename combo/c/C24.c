#include "unit.h"
#include "handle.h"
size_t drive(const uint8_t *s, size_t n, uint8_t x) {
    (void)s; (void)n; (void)x;
    Handle h = {0};
    nothing(&h);
    return idle(&h, x);
}
