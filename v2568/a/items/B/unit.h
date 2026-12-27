#include <stddef.h>
#include <stdint.h>
struct part { const char *data; int64_t left; };
struct sender {
  struct part now;        /* what is being sent */
  struct part next;       /* what follows; left == 0: nothing */
  int64_t max_speed;      /* most bytes to hand out per call; 0: no limit */
};
size_t send_more(struct sender *s, char *buffer, size_t size);
