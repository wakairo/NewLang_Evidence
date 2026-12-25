#define _GNU_SOURCE
#include <dlfcn.h>
#include <stdlib.h>
static long n, at = -2;
static int bad(void) { if (at == -2) { const char *s = getenv("OOM_AT"); at = s ? atol(s) : -1; } return ++n == at; }
void *__libc_malloc(size_t); void *__libc_calloc(size_t, size_t); void *__libc_realloc(void *, size_t);
void *malloc(size_t s) { return bad() ? 0 : __libc_malloc(s); }
void *calloc(size_t a, size_t s) { return bad() ? 0 : __libc_calloc(a, s); }
void *realloc(void *p, size_t s) { return bad() ? 0 : __libc_realloc(p, s); }
__attribute__((destructor)) static void end(void) { if (getenv("OOM_COUNT")) { char b[32]; int k = 0; long v = n; char t[32]; do t[k++] = '0' + v % 10; while (v /= 10); int j = 0; while (k) b[j++] = t[--k]; b[j++] = '\n'; extern long write(int, const void *, unsigned long); write(2, b, j); } }
