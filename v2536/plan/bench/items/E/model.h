#include "../test.h"
static size_t model(char *o, const uint32_t *t, int k)
{
  char *p = o;
  for(int i = 0; i < k; i++) {
    if(i % 5 == 0 && (!AFTER || i)) p += sprintf(p, "    ");
    p += sprintf(p, AFTER ? "0x%08x" : "0x%08xUL", t[i]);
    if(i + 1 < k) p += sprintf(p, i % 5 == 4 ? ",\n" : ", "); else if(!AFTER) *p++ = '\n';
  }
  return (size_t)(p - o);
}
static void t(const uint32_t *a, int k)
{
  static char w[100000]; size_t n = model(w, a, k), m = 0; char *b = NULL; FILE *f = open_memstream(&b, &m); CHECK(f); CHECK(write_table(f, a, k) == 0); fclose(f); CHECK(m == n && !memcmp(b, w, n)); free(b);
}
