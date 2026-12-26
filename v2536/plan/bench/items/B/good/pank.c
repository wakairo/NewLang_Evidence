#include "unit.h"
#include "port.h"

size_t send_more(struct sender *s, char *buffer, size_t size)
{
  size_t n;
  if(!s->now.left || !size)
    return 0;
  n = more((uint8_t *)buffer, size, (const uint8_t *)s->now.data, (size_t)s->now.left, s->max_speed);
  s->now.data += n;
  s->now.left -= (int64_t)n;
  if(!s->now.left && s->next.left) {
    s->now = s->next;
    s->next.left = 0;
  }
  return n;
}
