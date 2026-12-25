/* malloc を「確保して全体をゼロで埋める」に替える差し込み。ZERO なしは素通し（差し込み自体の費用をそろえる）。
   realloc は、NULL からは calloc、伸びる時は伸びた分だけを埋める。calloc はそのまま。 */
#define _GNU_SOURCE
#include <errno.h>
#include <fcntl.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <malloc.h>
extern void *__libc_malloc(size_t), *__libc_calloc(size_t, size_t), *__libc_realloc(void *, size_t);
#ifdef COUNT
static unsigned long n, b, big, rn, rb;
__attribute__((destructor)) static void f(void) {
  char s[200], *p = getenv("SHIM_OUT");
  int d = p ? open(p, O_WRONLY | O_CREAT | O_APPEND, 0644) : -1;
  int k = snprintf(s, sizeof s, "%s malloc=%lu bytes=%lu ge128K=%lu realloc=%lu grown=%lu\n", program_invocation_short_name, n, b, big, rn, rb);
  if (d >= 0 && write(d, s, k) != k) _exit(9);
}
#define C(x) x
#else
#define C(x)
#endif
void *malloc(size_t s) {
  C(n++; b += s; if (s >= 131072) big += s;)
#ifdef ZERO
  return __libc_calloc(1, s);
#else
  return __libc_malloc(s);
#endif
}
void *realloc(void *p, size_t s) {
  if (!p) return malloc(s);
  size_t o = malloc_usable_size(p);
  void *q = __libc_realloc(p, s);
  if (q && s > o) {
    C(rn++; rb += s - o;)
#ifdef ZERO
    memset((char *)q + o, 0, s - o);
#endif
  }
  return q;
}
