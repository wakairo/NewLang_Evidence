/* the C that everyone writes */
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
uint64_t fill(size_t n)
{
    size_t cap = 2, count = 0;
    uint32_t *a = calloc(cap, sizeof *a);
    if (!a) return UINT64_MAX;
    for (size_t i = 0; i < n; i++) {
        if (count == cap) {
            uint32_t *b = calloc(2 * cap, sizeof *b);
            if (!b) { free(a); return UINT64_MAX; }
            memcpy(b, a, cap * sizeof *a);
            free(a); a = b; cap *= 2;
        }
        a[count++] = i < 1000000 ? (uint32_t)i : 1;
    }
    uint64_t t = 0;
    for (size_t i = 0; i < count; i++) t += a[i];
    free(a);
    return t;
}
