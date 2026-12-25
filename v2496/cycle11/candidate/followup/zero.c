/* 全部を書き換える時の、ゼロ埋めの確保の余分な費用。malloc と calloc を、確保→全部書く→解放 で交互に21回 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
static void *(*volatile m)(size_t) = malloc; static void *(*volatile c)(size_t, size_t) = calloc; static void (*volatile f)(void *) = free; static void *(*volatile fill)(void *, int, size_t) = memset;
static double now(void) { struct timespec s; clock_gettime(CLOCK_MONOTONIC, &s); return (double)s.tv_sec * 1e9 + (double)s.tv_nsec; }
static int cmp(const void *a, const void *b) { double x = *(const double *)a, y = *(const double *)b; return (x > y) - (x < y); }
int main(void) {
    size_t z[] = {16, 256, 4096, 32768, 1 << 20};
    for (int i = 0; i < 5; i++) {
        double r[21], ns[21]; size_t n = z[i], k = 30000000 / (n / 8 + 100);
        for (int t = 0; t < 21; t++) {
            double a = now(); for (size_t j = 0; j < k; j++) { void *p = m(n); if (!p) return 1; fill(p, 1, n); f(p); }
            double b = now(); for (size_t j = 0; j < k; j++) { void *p = c(n, 1); if (!p) return 1; fill(p, 1, n); f(p); }
            double d = now(); r[t] = (d - b) / (b - a); ns[t] = (b - a) / (double)k;
        }
        qsort(r, 21, sizeof *r, cmp); qsort(ns, 21, sizeof *ns, cmp); printf("%zu\tcalloc/malloc %.2f (%.2f-%.2f)\tmalloc %.0f ns\n", n, r[10], r[2], r[18], ns[10]);
    } }
