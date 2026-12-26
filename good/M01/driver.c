#include "harness.h"
#include "unit.h"
#include "ext.h"
int main(void) {
T(go(5,7),35); C(1,1); T(go(5,0),0); C(1,1); T(go(0,7),0); C(0,0); F(1); T(go(5,7),7777); C(0,0);
return h_done(); }
