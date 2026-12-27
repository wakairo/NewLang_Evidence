#define _GNU_SOURCE
#include <ctype.h>
#include <math.h>
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

size_t pack(const uint8_t *in, size_t n, uint8_t *out) {
    size_t used = 0;
    for (size_t i = 0; i < n;) { size_t run = 1; while (i + run < n && run < 255 && in[i + run] == in[i]) run++; out[used++] = (uint8_t)run; out[used++] = in[i]; i += run; }
    return used;
}
long unpack(const uint8_t *in, size_t n, uint8_t *out, size_t size) {
    size_t used = 0;
    if (n % 2) return -1;
    for (size_t i = 0; i < n; i += 2) { if (size - used < in[i]) return -1; memset(out + used, in[i + 1], in[i]); used += in[i]; }
    return (long)used;
}
