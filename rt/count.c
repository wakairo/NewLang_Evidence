/* 確保と解放の回数を数える。-Wl,--wrap で、生成物からの呼出しだけを通す。終わる時に R19_COUNTS の file へ書く。 */
#include <stdio.h>
#include <stdlib.h>
static unsigned long obtained, released;
void *__real_malloc(size_t); void *__real_calloc(size_t, size_t); void *__real_realloc(void *, size_t);
void *__real_aligned_alloc(size_t, size_t); void __real_free(void *);
void *__wrap_malloc(size_t n) { void *p = __real_malloc(n); if (p) ++obtained; return p; }
void *__wrap_calloc(size_t n, size_t m) { void *p = __real_calloc(n, m); if (p) ++obtained; return p; }
void *__wrap_aligned_alloc(size_t a, size_t n) { void *p = __real_aligned_alloc(a, n); if (p) ++obtained; return p; }
void *__wrap_realloc(void *q, size_t n) { void *p = __real_realloc(q, n); if (p && !q) ++obtained; return p; }
void __wrap_free(void *p) { if (p) ++released; __real_free(p); }
__attribute__((destructor)) static void report(void) {
    const char *path = getenv("R19_COUNTS");
    FILE *f = path ? fopen(path, "w") : 0;
    if (f) { fprintf(f, "%lu %lu\n", obtained, released); fclose(f); }
}
