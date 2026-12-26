#include "harness.h"
#include "unit.h"
#include "ext.h"
int main(void) {
struct sink k = {.cap = 8};
uint8_t v[7] = {5,5,5,9,7,7,7};
T(rle_write(&k,v,7),0); C(1,1); T(k.n,6); T(k.b[0],3); T(k.b[1],5); T(k.b[2],1); T(k.b[3],9); T(k.b[4],3); T(k.b[5],7);
k.cap = 3; T(rle_write(&k,v,7),-2); C(1,1); k.cap = 8;
T(rle_write(&k,v,0),0); C(0,0); T(k.n,0);
F(1); T(rle_write(&k,v,7),-1); C(0,0);
return h_done(); }
