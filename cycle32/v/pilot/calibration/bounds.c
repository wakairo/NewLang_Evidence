#include <stdint.h>

/*@ requires \valid(p + (0 .. 1));
  @ assigns p[1];
  @ ensures p[1] == v;
  @*/
void last(uint32_t *p, uint32_t v) { p[1] = v; }
