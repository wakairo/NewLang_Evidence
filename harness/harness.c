#define _GNU_SOURCE
#include "harness.h"
#include <sys/mman.h>
int h_fail_at, h_allocs, h_frees, h_on, h_bad, h_checks;
static int h_try;
volatile int *h_shared;
void *__real_malloc(size_t); void *__real_calloc(size_t, size_t); void *__real_realloc(void *, size_t);
void *__real_aligned_alloc(size_t, size_t); void __real_free(void *);
static bool fails(void) { return h_on && ++h_try == h_fail_at; }
static void *got(void *p) { if (h_on && p) h_allocs++; return p; }
void *__wrap_malloc(size_t n) { return fails() ? NULL : got(__real_malloc(n)); }
void *__wrap_calloc(size_t n, size_t s) { return fails() ? NULL : got(__real_calloc(n, s)); }
void *__wrap_realloc(void *p, size_t n) { return fails() ? NULL : got(__real_realloc(p, n)); }
void *__wrap_aligned_alloc(size_t a, size_t n) { return fails() ? NULL : got(__real_aligned_alloc(a, n)); }
void __wrap_free(void *p) { if (h_on && p) h_frees++; __real_free(p); }
void h_init(void) { if (!h_shared) h_shared = mmap(NULL, 4096, PROT_READ | PROT_WRITE, MAP_SHARED | MAP_ANONYMOUS, -1, 0); }
void h_mark(void) { h_init(); h_shared[0] = 1; }
void h_begin(void) { h_allocs = h_frees = h_try = 0; h_on = 1; }
int h_done(void) { printf("%s checks %d bad %d\n", h_bad ? "NG" : "OK", h_checks, h_bad); return h_bad ? 1 : 0; }
