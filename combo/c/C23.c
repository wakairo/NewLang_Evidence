#include "unit.h"
#include "handle.h"
size_t drive(const uint8_t *s, size_t n, uint8_t x) {
    (void)s; (void)n; (void)x;
    Handle h = {0};
    uint32_t out = 0;
    bool ok = store_all(&h, s, n, &out);
    return (ok ? 1000000u : 0u) + out;
}
