#include "harness.h"
#include "unit.h"
int main(void) {
T(go(3,4),3004); C(2,2);
F(1); T(go(3,4),7777777); C(0,0);
F(2); T(go(3,4),7777777); C(1,1);
T(go(0,4),4); C(1,1);
T(go(3,SIZE_MAX),7777777); C(1,1);
return h_done(); }
