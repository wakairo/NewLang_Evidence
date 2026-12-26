#include "harness.h"
#include "unit.h"
#include "ext.h"
int main(void) {
int16_t v[4] = {1,2,3,4};
T(go(v,4,1,2),2); T(v[0],1); T(v[1],-2); T(v[2],-3); T(v[3],4);
T(go(v,4,4,0),0); T(go(v,4,3,2),100); T(go(v,4,5,0),200); T(v[3],4);
return h_done(); }
