#include "unit.h"
#include "handle.h"
size_t drive(const uint8_t *s, size_t n, uint8_t x) {
    (void)s; (void)n; (void)x;
    Source src = {s, n};
    struct sink_s sink = {0, 0};
    size_t moved = pump(&src, &sink, x);
    return moved * 1000 + sink.sum;
}
