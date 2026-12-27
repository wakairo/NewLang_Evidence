#include <stdlib.h>
#include "unit.h"

/* Writes the text to `to` and returns its length. */
static size_t table_text(char *to, size_t size, const uint32_t *table, size_t k)
{
  size_t at = 0;
  for(size_t n = 0; n < k; n++)
    at += (size_t)snprintf(to + at, size - at, "%s0x%08lx%s", n == 0 || n % 5 ? "" : "    ", (unsigned long)table[n],
                           n == k - 1 ? "" : n % 5 == 4 ? ",\n" : ", ");
  return at;
}

int write_table(FILE *out, const uint32_t *table, int k)
{
  size_t size = (size_t)k * 18 + 1, n;
  char *text = malloc(size);
  int bad;
  if(!text)
    return -1;
  n = table_text(text, size, table, (size_t)k);
  bad = fwrite(text, 1, n, out) != n;
  free(text);
  return bad ? -1 : 0;
}
