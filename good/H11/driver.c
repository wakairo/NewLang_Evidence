#include "harness.h"
#include "unit.h"
int main(void) {
T(go(5,false),5); C(1,1);
T(go(5,true),20); C(1,1);
F(1); T(go(5,true),7777); C(0,0);
F(1); T(go(5,false),7777); C(0,0);
return h_done(); }
