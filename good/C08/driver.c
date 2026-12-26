#include "harness.h"
#include "unit.h"
#include "ext.h"
int main(void) {
uint8_t o[5] = {0,0,0,0,99};
go(o); T(o[0],2); T(o[1],3); T(o[2],4); T(o[3],1); T(o[4],99);
return h_done(); }
