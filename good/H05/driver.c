#include "harness.h"
#include "unit.h"
int main(void) {
T(go(5,true),5); C(1,1);
T(go(5,false),1005); C(1,1);
F(1); T(go(5,true),7777); C(0,0);
T(go(0,false),1000); C(0,0);
T(go(0,true),0); C(0,0);
return h_done(); }
