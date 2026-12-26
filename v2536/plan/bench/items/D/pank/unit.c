#include <stddef.h>
#include <stdlib.h>
#include "unit.h"
#include "port.h"

#define LIMIT 2047

char *quote(const char *s)
{
  size_t used;
  char *out = malloc(LIMIT + 1);
  if(!out)
    return NULL;
  if(!quote_into(s, (uint8_t *)out, LIMIT, &used)) {
    free(out);
    return NULL;
  }
  out[used] = 0;
  return out;
}
