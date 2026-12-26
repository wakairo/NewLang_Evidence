#include "harness.h"
#include "unit.h"
int main(void) {
T(go(5,7),35); C(1,1);
T(go(300,255),76500); C(1,1);
T(go(0,7),0); C(0,0);
F(1); T(go(5,7),4294967295u); C(0,0);
return h_done(); }
