#include <stddef.h>
#include <stdint.h>

#if REVISION != 1 && REVISION != 2
#error Select revision 1 or 2
#endif

static uint8_t at(const uint8_t *in, size_t start, size_t step)
{
#if REVISION == 2
    return in[(start + step) % 16u];
#else
    return in[start + step];
#endif
}

int32_t select_bytes(const uint8_t *in, size_t in_len,
                     uint8_t *out, size_t out_len,
                     uint8_t start, uint8_t count, uint8_t threshold, uint8_t capacity)
{
    if (in_len != 16u || out_len != 16u || capacity > 16u) {
        return -1;
    }
#if REVISION == 2
    if (start >= 16u || count > 16u) {
        return -1;
    }
#else
    if (start > 16u || count > 16u - start) {
        return -1;
    }
#endif

    uint8_t filtered[16] = {0};
#if REVISION == 2
    uint8_t seen[256] = {0};
#endif
    size_t written = 0;
    for (size_t step = 0; step < count; ++step) {
        uint8_t value = at(in, start, step);
        if (value < threshold) {
            continue;
        }
#if REVISION == 2
        if (seen[value]) {
            continue;
        }
        seen[value] = 1;
#endif
        filtered[written++] = value;
    }
    if (written > capacity) {
        return -2;
    }
    for (size_t index = 0; index < written; ++index) {
        out[index] = filtered[index];
    }
    return (int32_t)written;
}
