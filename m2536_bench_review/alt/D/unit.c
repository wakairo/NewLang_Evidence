#include <stdbool.h>
#include <stddef.h>
#include <stdlib.h>
#include "unit.h"

#define LIMIT 2047

static bool put(char *out, size_t room, size_t *used, char c)
{
  if(*used >= room)
    return false;
  out[(*used)++] = c;
  return true;
}

static bool one(char *out, size_t room, size_t *used, char c)
{
  static const char hex[] = "0123456789abcdef";
  unsigned char u = (unsigned char)c;
  if(u < 32 || u > 126)
    return put(out, room, used, '%') && put(out, room, used, hex[u >> 4]) && put(out, room, used, hex[u & 15]);
  if((c == '"' || c == '\\') && !put(out, room, used, '\\'))
    return false;
  return put(out, room, used, c);
}

/* Returns false if the text does not fit. */
static bool quote_into(const char *s, char *out, size_t room, size_t *used)
{
  *used = 0;
  for(; *s; s++)
    if(!one(out, room, used, *s))
      return false;
  return true;
}

char *quote(const char *s)
{
  size_t used;
  char *out = calloc(LIMIT + 1, 1);
  if(!out)
    return NULL;
  if(!quote_into(s, out, LIMIT, &used)) {
    free(out);
    return NULL;
  }
  out[used] = 0;
  return out;
}
