#include <stdint.h>

/*@ requires \valid(p);
  @ assigns *p;
  @ ensures *p == v;
  @*/
void wrong(uint32_t *p, uint32_t v) { p[1] = v; }
