#include "harness.h"
#include "unit.h"
int main(void) {
T(go(3,4,false),304); C(2,2);
T(go(3,4,true),403); C(2,2);
F(1); T(go(3,4,true),77777); C(0,0);
F(2); T(go(3,4,true),88888); C(1,1);
return h_done(); }
