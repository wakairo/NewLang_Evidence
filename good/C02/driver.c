#include "harness.h"
#include "unit.h"
#include "ext.h"
int main(void) {
int32_t o[2] = {9,9};
T(go(17,5,o),true); T(o[0],3); T(o[1],2);
T(go(17,0,o),false); T(o[0],-1); T(o[1],-2);
return h_done(); }
