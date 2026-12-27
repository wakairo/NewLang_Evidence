#define _GNU_SOURCE
#include <ctype.h>
#include <math.h>
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static const char letters[] = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";
size_t encode64(const uint8_t *in, size_t n, char *out) {
    size_t used = 0;
    for (size_t i = 0; i < n; i += 3) {
        uint32_t v = (uint32_t)in[i] << 16 | (i + 1 < n ? (uint32_t)in[i + 1] << 8 : 0) | (i + 2 < n ? in[i + 2] : 0);
        out[used++] = letters[v >> 18]; out[used++] = letters[v >> 12 & 63];
        out[used++] = i + 1 < n ? letters[v >> 6 & 63] : '='; out[used++] = i + 2 < n ? letters[v & 63] : '=';
    }
    return used;
}
long decode64(const char *in, size_t n, uint8_t *out) {
    uint32_t v = 0; int bits = 0; long used = 0;
    while (n > 0 && in[n - 1] == '=') n--;
    for (size_t i = 0; i < n; i++) {
        const char *p = memchr(letters, in[i], 64);
        if (!p) return -1;
        v = v << 6 | (uint32_t)(p - letters); bits += 6;
        if (bits >= 8) { bits -= 8; out[used++] = (uint8_t)(v >> bits); }
    }
    return used;
}
