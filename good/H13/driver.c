#include "harness.h"
#include "unit.h"
int main(void) {
T(go(9),9); C(1,1);
F(1); T(go(9),255); C(0,0);
return h_done(); }
