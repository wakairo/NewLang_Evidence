#include "harness.h"
#include "unit.h"
#include "ext.h"
int main(void) {
uint8_t v[6] = {1,2,3,4,5,6};
T(go(v,6,0,3,3),true); T(v[0],4); T(v[2],6); T(v[3],4);

T(go(v,6,1,1,0),true); T(go(v,6,5,0,2),false);
TRAP(go(v,6,0,2,3)); TRAP(go(v,6,2,2,1)); TRAP(go(v,6,3,1,3));
T(v[1],5);
return h_done(); }
