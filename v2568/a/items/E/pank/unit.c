#include <stdlib.h>
#include "unit.h"
#include "port.h"

int write_table(FILE *out, const uint32_t *table, int k)
{
  size_t size = (size_t)k * 18 + 1, n;
  char *text = malloc(size);
  int bad;
  if(!text)
    return -1;
  n = table_text((uint8_t *)text, size, table, (size_t)k);
  bad = fwrite(text, 1, n, out) != n;
  free(text);
  return bad ? -1 : 0;
}
