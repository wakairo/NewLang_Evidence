/* Counts allocations through the linker's --wrap option and reports at exit. */
#include <stdio.h>
#include <stdlib.h>
void *__real_malloc(size_t); void *__real_calloc(size_t, size_t); void __real_free(void *);
static unsigned long allocs, frees;
static void report(void) { fprintf(stderr, "allocs=%lu frees=%lu\n", allocs, frees); }
static void once(void) { static int done; if (!done) { done = 1; atexit(report); } }
void *__wrap_malloc(size_t n) { void *p; once(); p = __real_malloc(n); if (p) allocs++; return p; }
void *__wrap_calloc(size_t a, size_t b) { void *p; once(); p = __real_calloc(a, b); if (p) allocs++; return p; }
void __wrap_free(void *p) { once(); if (p) frees++; __real_free(p); }
__attribute__((constructor)) static void start(void) { once(); }
