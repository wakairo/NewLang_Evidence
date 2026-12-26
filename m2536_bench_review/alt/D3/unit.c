#include <stdlib.h>
#include "unit.h"
/* two passes, exact size */
static size_t len1(unsigned char u) { return u < 32 || u > 126 ? 3 : u == '"' || u == '\\' ? 2 : 1; }
char *quote(const char *s)
{
  size_t n = 0; char *o, *p;
  for(const char *q = s; *q; q++) { n += len1((unsigned char)*q); if(n > 2047) return NULL; }
  p = o = realloc(NULL, n + 1); if(!o) return NULL;
  for(; *s; s++) { unsigned char u = (unsigned char)*s; size_t k = len1(u);
    if(k == 3) { *p++ = '%'; *p++ = "0123456789abcdef"[u >> 4]; *p++ = "0123456789abcdef"[u & 15]; } else { if(k == 2) *p++ = '\\'; *p++ = *s; } }
  *p = 0; return o;
}
