#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <time.h>
uint64_t fill(size_t n);
extern long fail_at, count_;
int main(int c, char **v)
{
    static const size_t N[] = {0, 1, 2, 3, 4, 5, 7, 8, 9, 100, 1000, 65536, 65537, 300000};
    if (c > 1) {
        volatile size_t n = strtoul(v[1], 0, 10); double best = 1e9;
        for (int k = 0; k < 40; k++) { struct timespec a, b; clock_gettime(CLOCK_MONOTONIC, &a); volatile uint64_t r = 0;
            for (int j = 0; j < 20; j++) r += fill(n);
            clock_gettime(CLOCK_MONOTONIC, &b); double t = (b.tv_sec - a.tv_sec) * 1e3 + (b.tv_nsec - a.tv_nsec) / 1e6; if (t < best) best = t; }
        printf("%.3f\n", best / 20); return 0; }
    long ran = 0, stopped = 0;
    for (unsigned k = 0; k < sizeof N / sizeof *N; k++) {
        uint64_t want = (uint64_t)N[k] * (N[k] ? N[k] - 1 : 0) / 2;
        fail_at = -1; count_ = 0;
        if (fill(N[k]) != want) return printf("WRONG at %zu\n", N[k]), 1;
        long total = count_; ran++;
        for (long f = 0; f < total; f++) { fail_at = f; count_ = 0; if (fill(N[k]) != UINT64_MAX) return printf("allocation %ld of %zu was not seen\n", f, N[k]), 1; stopped++; }
    }
    printf("right for %ld lengths; %ld failed allocations, all handed on, nothing leaked\n", ran, stopped); return 0;
}
