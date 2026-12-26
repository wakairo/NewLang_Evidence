#include "harness.h"
#include "unit.h"
int main(void) {
T(go(5,0),5); C(1,1);
T(go(5,1),1005); C(1,1);
T(go(5,2),7); C(1,1);
F(1); T(go(5,1),7777); C(0,0);
return h_done(); }
