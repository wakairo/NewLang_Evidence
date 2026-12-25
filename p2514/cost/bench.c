/* One call of a small function with four pointers, from another translation unit. */
#include <stdint.h>
#include <stdbool.h>
#include <stdio.h>
#include <time.h>
bool mix4(const uint32_t *a, const uint64_t *b, const uint16_t *c, size_t c_len, uint64_t *out);
int main(void) {
    static uint32_t a[64]; static uint64_t b[64], o[64]; static uint16_t c[64]; volatile size_t n = 5;
    for (int i = 0; i < 64; ++i) a[i] = i & 1, b[i] = i;
    double best = 1e9; uint64_t s = 0;
    for (int r = 0; r < 15; ++r) { struct timespec x, y; clock_gettime(CLOCK_MONOTONIC, &x);
        for (int i = 0; i < 20000000; ++i) { int k = i & 63; s += mix4(a + k, b + k, c + (k & 31), n, o + k); }
        clock_gettime(CLOCK_MONOTONIC, &y); double t = (y.tv_sec - x.tv_sec) * 1e9 + (y.tv_nsec - x.tv_nsec); if (t < best) best = t; }
    printf("%.2f ns/call %llu\n", best / 20000000, (unsigned long long)s); return 0; }
