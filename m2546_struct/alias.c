#include <stdint.h>
#include <stdio.h>
struct tok { int type, start, end, size; };
#ifdef MAY
struct __attribute__((may_alias)) nl_t { int32_t a, b, c, d; };
#else
struct nl_t { int32_t a, b, c, d; };
#endif
#ifdef SCALAR
static void g(void *p) { *(int32_t *)((char *)p + 4) = 2; }
#else
static void g(void *p) { ((struct nl_t *)p)->b = 2; }
#endif
__attribute__((noinline)) int f(struct tok *a, void *b) { a->start = 1; g(b); return a->start; }
int main(void) { struct tok t = {0}; printf("%d\n", f(&t, &t)); }
