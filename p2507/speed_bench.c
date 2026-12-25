#define main pank_main
#include "heap.c"
#undef main
#include <stdio.h>
#include <string.h>
#include <time.h>
__attribute__((noinline)) static void c_fill(uint8_t *p, size_t n, uint8_t v) { for (size_t i = 0; i < n; ++i) p[i] = v; }
__attribute__((noinline)) static uint32_t c_sum(const uint8_t *p, size_t n) { uint32_t t = 0; for (size_t i = 0; i < n; ++i) t = t % 65536 + p[i]; return t; }
typedef struct { uint8_t *d; size_t len, used; } T;
static _Bool c_push(T *t, uint8_t x) { if (t->used < t->len) { t->d[t->used++] = x; return 1; } return 0; }
static void *(*volatile c_calloc)(size_t, size_t) = calloc; static void (*volatile c_free)(void *) = free;
__attribute__((noinline)) static uint32_t c_cycle(size_t n) { void *p = c_calloc(n, 1); if (!p) return 0; c_free(p); return 1; }
__attribute__((noinline)) static uint32_t c_work(size_t n, uint8_t v) { uint8_t *p = c_calloc(n, 1); if (!p) return 0; c_fill(p, n, v); uint32_t r = c_sum(p, n); c_free(p); return r; }
__attribute__((noinline)) static uint32_t c_pushes(size_t n, uint8_t v) { T t = { c_calloc(n, 1), n, 0 }; if (!t.d) return 0; for (size_t i = 0; i < n; ++i) (void)c_push(&t, v); uint32_t r = c_sum(t.d, t.used); c_free(t.d); return r; }
__attribute__((noinline)) static uint32_t p_cycle(size_t n) { return nl_fn_10(n); }
__attribute__((noinline)) static uint32_t p_work(size_t n, uint8_t v) { return nl_fn_16(n, v); }
__attribute__((noinline)) static uint32_t p_pushes(size_t n, uint8_t v) { return nl_fn_14(n, v); }
static double now(void) { struct timespec t; clock_gettime(CLOCK_PROCESS_CPUTIME_ID, &t); return t.tv_sec + t.tv_nsec * 1e-9; }
#define RUN(name, c, p, k) do { double a = 1e9, b = 1e9; uint32_t x = 0, y = 0; for (int r = 0; r < 15; ++r) { double s = now(); for (size_t i = 0; i < (k); ++i) x += c; double m = now(); for (size_t i = 0; i < (k); ++i) y += p; double e = now(); if (m - s < a) a = m - s; if (e - m < b) b = e - m; } printf("%-16s C %8.1f ns  Pank %8.1f ns  %.2f %s\n", name, a / (k) * 1e9, b / (k) * 1e9, b / a, x == y ? "" : "DIFFERENT"); } while (0)
static volatile size_t M=64; static volatile size_t N[2] = {1u<<20, 4096}; static volatile uint8_t V = 3;
int main(void) {
    RUN("cycle 16", c_cycle(16), p_cycle(16), 200000);
    RUN("cycle 4096", c_cycle(4096), p_cycle(4096), 100000);
    RUN("cycle 1M", c_cycle(1 << 20), p_cycle(1 << 20), 1000);
    RUN("work 64", c_work(M, V), p_work(M, V), 50000);
    RUN("work 4096", c_work(4096, 3), p_work(4096, 3), 1000);
    RUN("work 1M", c_work(1 << 20, 3), p_work(1 << 20, 3), 5);
    RUN("push 4096", c_pushes(N[(4096)==4096], V), p_pushes(N[(4096)==4096], V), 1000);
    RUN("push 1M", c_pushes(N[(1 << 20)==4096], V), p_pushes(N[(1 << 20)==4096], V), 5);
}
