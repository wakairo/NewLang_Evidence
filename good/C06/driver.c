#include "harness.h"
#include "unit.h"
#include "ext.h"
int main(void) {
uint8_t v[3] = {11,22,33};
x_set(0); T(go(v,3),11); x_set(2); T(go(v,3),33); x_set(3); T(go(v,3),255); x_set(SIZE_MAX); T(go(v,3),255); x_set(0); T(go(v,0),255);
return h_done(); }
