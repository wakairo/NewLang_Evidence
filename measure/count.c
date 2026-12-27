#include <stdio.h>
#include <stdlib.h>
static size_t got, freed;
void *__real_malloc(size_t); void *__real_calloc(size_t, size_t); void *__real_aligned_alloc(size_t, size_t); void *__real_realloc(void *, size_t); void __real_free(void *);
void *__wrap_malloc(size_t n) { void *p = __real_malloc(n); got += p != NULL; return p; }
void *__wrap_calloc(size_t n, size_t m) { void *p = __real_calloc(n, m); got += p != NULL; return p; }
void *__wrap_aligned_alloc(size_t a, size_t n) { void *p = __real_aligned_alloc(a, n); got += p != NULL; return p; }
void *__wrap_realloc(void *q, size_t n) { return __real_realloc(q, n); }
void __wrap_free(void *p) { freed += p != NULL; __real_free(p); }
__attribute__((destructor)) static void say(void) { fprintf(stderr, "COUNT %zu %zu\n", got, freed); }
