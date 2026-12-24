#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
bool core_fn(uint8_t *dst, const uint8_t *src, size_t n, size_t off)
{
    if (n > 16 || off > n)
        return false;
    size_t left = n - off;
    if (left > 8)
        return false;
    for (size_t i = 0, from = off; i < left; i++, from++) {
        if (from >= n)
            return false;
        dst[i] = src[from];
    }
    return true;
}
