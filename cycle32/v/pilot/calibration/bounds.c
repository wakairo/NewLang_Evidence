#include <stdint.h>

/*@ requires \valid(p + (0 .. n-1));
  @ requires 0 < n <= 4096;
  @ assigns p[n-1];
  @ ensures p[n-1] == v;
  @*/
void last(uint32_t *p, unsigned n, uint32_t v) { p[n-1] = v; }

/*@ requires \valid(p);
  @ assigns *p;
  @ ensures *p == v;
  @*/
void wrong(uint32_t *p, uint32_t v) { p[1] = v; }
