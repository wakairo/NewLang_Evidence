#include <string.h>
#include "unit.h"

/* Copies what fits and returns the number of bytes. */
static size_t more(char *to, size_t room, const char *from, size_t left, int64_t speed)
{
  size_t n = left <= room ? left : room;
  if(speed && (uint64_t)speed < n)
    n = (size_t)speed;
  memcpy(to, from, n);
  return n;
}

size_t send_more(struct sender *s, char *buffer, size_t size)
{
  size_t n;
  if(!s->now.left || !size)
    return 0;
  n = more(buffer, size, s->now.data, (size_t)s->now.left, s->max_speed);
  s->now.data += n;
  s->now.left -= (int64_t)n;
  if(!s->now.left && s->next.left) {
    s->now = s->next;
    s->next.left = 0;
  }
  return n;
}
