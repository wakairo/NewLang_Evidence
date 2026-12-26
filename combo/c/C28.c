#include "unit.h"
#include "handle.h"
size_t drive(const uint8_t *s, size_t n, uint8_t x) {
    (void)s; (void)n; (void)x;
    uint8_t nine = 9;
    const char *name = x < 2 ? NULL : x == 2 ? "ab" : x == 3 ? "ac" : "";
    return kind(name, "ab", x == 1 ? &nine : NULL);
}
