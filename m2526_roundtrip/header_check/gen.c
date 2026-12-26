#include "ext.h"
#define INT_OK(e, bytes, sgn) _Static_assert(sizeof(e) == (bytes) && ((__typeof__(e))-1 < 0) == (sgn), "field type")
INT_OK(((struct conn *)0)->fd, 4, 1);
INT_OK(((struct conn *)0)->used, 8, 0);
INT_OK(((struct conn *)0)->total, 8, 0);
/* functions: the header's own declaration must accept this pointer type */
static db *(*const nl_c0)(const char *, int) = db_open;
static int (*const nl_c1)(db *, const void *, size_t) = db_put;
static void (*const nl_c2)(db *) = db_close;
#ifdef BADFN
static long (*const nl_c3)(char *, size_t) = legacy;
#endif
#ifdef BADFIELD
INT_OK(((struct conn *)0)->fd, 8, 1);
#endif
#ifdef BADCONST
static int (*const nl_c4)(const db *, const void *, size_t) = db_put;
#endif
uint64_t f(struct conn *c, const uint8_t *p, size_t n){ c->used = c->used + (uint64_t)n; return c->total; }
int g(db *d, const uint8_t *p, size_t n){ return nl_c1(d, p, n); }
#ifdef REFFIELD
uint64_t h(struct conn *c){ uint64_t *q = &c->total; return *q; }
#endif
