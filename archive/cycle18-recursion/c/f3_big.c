#define _GNU_SOURCE
#include <ctype.h>
#include <math.h>
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

size_t big_add(const uint32_t *a, size_t n, const uint32_t *b, size_t m, uint32_t *out) {
    uint64_t carry = 0; size_t i = 0;
    for (; i < n || i < m || carry; i++) { carry += (i < n ? a[i] : 0) + (uint64_t)(i < m ? b[i] : 0); out[i] = (uint32_t)carry; carry >>= 32; }
    return i;
}
void big_multiply(const uint32_t *a, size_t n, const uint32_t *b, size_t m, uint32_t *out) {
    memset(out, 0, (n + m) * sizeof *out);
    for (size_t i = 0; i < n; i++) {
        uint64_t carry = 0;
        for (size_t j = 0; j < m; j++) { carry += (uint64_t)a[i] * b[j] + out[i + j]; out[i + j] = (uint32_t)carry; carry >>= 32; }
        out[i + m] = (uint32_t)carry;
    }
}
