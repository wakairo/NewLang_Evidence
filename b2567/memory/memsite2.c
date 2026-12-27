/* LD_PRELOAD: who holds the memory when it is at its most. Each allocation keeps the chain of its callers (frame pointers).
 * At each new maximum (+2%) the live bytes per chain are saved; MEMSITE names the file for them. */
#define _GNU_SOURCE
#include <dlfcn.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define DEPTH 24
#define SITES (1 << 17)
extern void *__libc_malloc(size_t); extern void *__libc_realloc(void *, size_t); extern void __libc_free(void *); extern void *__libc_memalign(size_t, size_t);
typedef struct Head { uint64_t n; uint32_t site, magic; struct Head *prev, *next; } Head;
static Head *first; static uint64_t at; static int hit;
static void uniq(void);
static struct { void *pc[DEPTH]; uint64_t live, count, top, topcount, total, calls; } *S;
static uint64_t live, peak, saved, nsites; static uintptr_t stack_top; static void *base;
static void init(void) { if (S) return; S = __libc_malloc(SITES * sizeof *S); memset(S, 0, SITES * sizeof *S); stack_top = 0; const char *a_ = getenv("MEMSITE_AT"); if (a_) at = strtoull(a_, 0, 10) << 20; FILE *f = fopen("/proc/self/maps", "r"); char l[512]; unsigned long a, b; while (fgets(l, sizeof l, f)) { if (sscanf(l, "%lx-%lx", &a, &b) == 2) { if (!base && strstr(l, "newlangc")) base = (void *)a; if (strstr(l, "[stack]")) stack_top = b; } } fclose(f); }
static uint32_t site(void) {
    void *pc[DEPTH] = {0}; void **fp = __builtin_frame_address(0); int k = 0;
    for (int i = 0; i < DEPTH + 2; ++i) { if ((uintptr_t)fp < 4096 || (uintptr_t)fp >= stack_top - 16 || ((uintptr_t)fp & 7)) break; void *r = fp[1]; void **n = fp[0]; if (i >= 1 && k < DEPTH) pc[k++] = r; if (n <= fp) break; fp = n; }
    uint64_t h = 1469598103934665603u; for (int i = 0; i < k; ++i) h = (h ^ (uintptr_t)pc[i]) * 1099511628211u; h ^= h >> 31;
    uint32_t i = h % SITES; for (;;) { if (!S[i].calls) { if (nsites > SITES * 9 / 10) return 0; ++nsites; memcpy(S[i].pc, pc, sizeof pc); return i; } if (!memcmp(S[i].pc, pc, sizeof pc)) return i; i = (i + 1) % SITES; } }
static void add(Head *h, size_t n) { init(); h->n = n; h->magic = 0x51ae51ae; h->site = site(); S[h->site].calls++; S[h->site].total += n; S[h->site].live += n; S[h->site].count++; live += n; h->prev = 0; h->next = first; if (first) first->prev = h; first = h; if (at && !hit && live > at) { hit = 1; uniq(); } if (live > peak) peak = live; if (live > saved + saved / 50 + 65536) { saved = live; for (uint32_t i = 0; i < SITES; ++i) { S[i].top = S[i].live; S[i].topcount = S[i].count; } } }
static void sub(Head *h) { S[h->site].live -= h->n; S[h->site].count--; live -= h->n; if (h->prev) h->prev->next = h->next; else first = h->next; if (h->next) h->next->prev = h->prev; }
/* How much of the live tables is the same entry at the same index as in another live table. */
static void uniq(void) {
    static const size_t w[] = {440, 128, 536};
    for (int q = 0; q < 3; ++q) {
        size_t cap = 1 << 24, blocks = 0, total = 0, uniqn = 0, empty = 0; uint64_t *t = __libc_malloc(cap * 8); memset(t, 0, cap * 8);
        for (Head *h = first; h; h = h->next) {
            if (h->n % w[q] || h->n < 8 * w[q] || (q && h->n % 440 == 0 && h->n % 14080 == 0)) continue;
            ++blocks; const uint64_t *e = (const uint64_t *)(h + 1);
            for (size_t i = 0; i < h->n / w[q]; ++i, e += w[q] / 8) {
                uint64_t x = i * 11400714819323198485u + 1, z = 0; for (size_t k = 0; k < w[q] / 8; ++k) { x = (x ^ e[k]) * 0x9E3779B97F4A7C15u; x ^= x >> 29; z |= e[k]; }
                ++total; if (!z) { ++empty; continue; } if (!x) x = 1; size_t j = x & (cap - 1); while (t[j] && t[j] != x) j = (j + 1) & (cap - 1); if (!t[j]) { t[j] = x; ++uniqn; if (uniqn > cap * 9 / 10) break; } } }
        fprintf(stderr, "UNIQ width %zu: blocks %zu entries %zu (%zu MB) unused %zu distinct %zu (%zu MB)\n", w[q], blocks, total, total * w[q] >> 20, empty, uniqn, uniqn * w[q] >> 20);
        __libc_free(t); } }
__attribute__((noinline)) static void *get(size_t n) { Head *h = __libc_malloc(n + sizeof *h); if (!h) return 0; add(h, n); return h + 1; }
void *malloc(size_t n) { void *p = get(n); __asm__(""); return p; }
void *calloc(size_t a, size_t b) { if (b && a > SIZE_MAX / b) return 0; void *p = get(a * b); if (p) memset(p, 0, a * b); return p; }
void *realloc(void *p, size_t n) { if (!p) { void *q = get(n); __asm__(""); return q; } Head *h = (Head *)p - 1; if (h->magic != 0x51ae51ae) return __libc_realloc(p, n); void *q = get(n); if (!q) return 0; memcpy(q, p, h->n < n ? h->n : n); sub(h); h->magic = 0; __libc_free(h); return q; }
void free(void *p) { if (!p) return; Head *h = (Head *)p - 1; if (h->magic != 0x51ae51ae) { __libc_free(p); return; } sub(h); h->magic = 0; __libc_free(h); }
__attribute__((destructor)) static void done(void) { const char *o = getenv("MEMSITE"); if (!o || !S) return; FILE *f = fopen(o, "w"); if (!f) return; fprintf(f, "%lu %lu %p\n", peak, saved, base); for (uint32_t i = 0; i < SITES; ++i) if (S[i].top || S[i].total > 1 << 20) { fprintf(f, "%lu %lu %lu %lu", S[i].top, S[i].topcount, S[i].total, S[i].calls); for (int k = 0; k < DEPTH && S[i].pc[k]; ++k) fprintf(f, " %lx", (uintptr_t)S[i].pc[k] - (uintptr_t)base); fputc('\n', f); } fclose(f); }
