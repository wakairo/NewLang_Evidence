#include "unit.h"
size_t send_more(struct sender *s, char *buffer, size_t size)
{
  size_t n = 0;
  while(n < size && s->now.left > 0 && (!s->max_speed || (int64_t)n < s->max_speed)) { buffer[n++] = *s->now.data++; s->now.left--; }
  if(n && !s->now.left && s->next.left) { s->now = s->next; s->next.data = NULL; s->next.left = 0; }
  return n;
}
