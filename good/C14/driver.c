#include "harness.h"
#include "unit.h"
#include "ext.h"
int main(void) {
uint8_t v[3] = {1,2,3};
T(go(v,0),true); TRAP(go(v,3)); TRAP(go(v,1)); T(v[0],1);
return h_done(); }
