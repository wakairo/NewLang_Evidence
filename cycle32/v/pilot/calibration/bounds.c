#include <stdint.h>

/*@ requires \valid(p);
  @ assigns *p;
  @ ensures *p == v;
  @*/
void last(uint32_t *p, uint32_t v) { p[0] = v; }
