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
typedef struct { uint64_t n; uint32_t site, magic; } Head;
static struct { void *pc[DEPTH]; uint64_t live, count, top, topcount, total, calls; } *S;
static uint64_t live, peak, saved, nsites; static uintptr_t stack_top; static void *base;
static void init(void) { if (S) return; S = __libc_malloc(SITES * sizeof *S); memset(S, 0, SITES * sizeof *S); stack_top = 0; FILE *f = fopen("/proc/self/maps", "r"); char l[512]; unsigned long a, b; while (fgets(l, sizeof l, f)) { if (sscanf(l, "%lx-%lx", &a, &b) == 2) { if (!base && strstr(l, "newlangc")) base = (void *)a; if (strstr(l, "[stack]")) stack_top = b; } } fclose(f); }
static uint32_t site(void) {
    void *pc[DEPTH] = {0}; void **fp = __builtin_frame_address(0); int k = 0;
    for (int i = 0; i < DEPTH + 2; ++i) { if ((uintptr_t)fp < 4096 || (uintptr_t)fp >= stack_top - 16 || ((uintptr_t)fp & 7)) break; void *r = fp[1]; void **n = fp[0]; if (i >= 1 && k < DEPTH) pc[k++] = r; if (n <= fp) break; fp = n; }
    uint64_t h = 1469598103934665603u; for (int i = 0; i < k; ++i) h = (h ^ (uintptr_t)pc[i]) * 1099511628211u; h ^= h >> 31;
    uint32_t i = h % SITES; for (;;) { if (!S[i].calls) { if (nsites > SITES * 9 / 10) return 0; ++nsites; memcpy(S[i].pc, pc, sizeof pc); return i; } if (!memcmp(S[i].pc, pc, sizeof pc)) return i; i = (i + 1) % SITES; } }
static void add(Head *h, size_t n) { init(); h->n = n; h->magic = 0x51ae51ae; h->site = site(); S[h->site].calls++; S[h->site].total += n; S[h->site].live += n; S[h->site].count++; live += n; if (live > peak) peak = live; if (live > saved + saved / 50 + 65536) { saved = live; for (uint32_t i = 0; i < SITES; ++i) { S[i].top = S[i].live; S[i].topcount = S[i].count; } } }
static void sub(Head *h) { S[h->site].live -= h->n; S[h->site].count--; live -= h->n; }
__attribute__((noinline)) static void *get(size_t n) { Head *h = __libc_malloc(n + sizeof *h); if (!h) return 0; add(h, n); return h + 1; }
void *malloc(size_t n) { void *p = get(n); __asm__(""); return p; }
void *calloc(size_t a, size_t b) { if (b && a > SIZE_MAX / b) return 0; void *p = get(a * b); if (p) memset(p, 0, a * b); return p; }
void *realloc(void *p, size_t n) { if (!p) { void *q = get(n); __asm__(""); return q; } Head *h = (Head *)p - 1; if (h->magic != 0x51ae51ae) return __libc_realloc(p, n); void *q = get(n); if (!q) return 0; memcpy(q, p, h->n < n ? h->n : n); sub(h); h->magic = 0; __libc_free(h); return q; }
void free(void *p) { if (!p) return; Head *h = (Head *)p - 1; if (h->magic != 0x51ae51ae) { __libc_free(p); return; } sub(h); h->magic = 0; __libc_free(h); }
__attribute__((destructor)) static void done(void) { const char *o = getenv("MEMSITE"); if (!o || !S) return; FILE *f = fopen(o, "w"); if (!f) return; fprintf(f, "%lu %lu %p\n", peak, saved, base); for (uint32_t i = 0; i < SITES; ++i) if (S[i].top || S[i].total > 1 << 20) { fprintf(f, "%lu %lu %lu %lu", S[i].top, S[i].topcount, S[i].total, S[i].calls); for (int k = 0; k < DEPTH && S[i].pc[k]; ++k) fprintf(f, " %lx", (uintptr_t)S[i].pc[k] - (uintptr_t)base); fputc('\n', f); } fclose(f); }
