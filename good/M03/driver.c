#include "harness.h"
#include "unit.h"
#include "ext.h"
int main(void) {
T(go(2),42); C(2,2); T(go(5),42); C(2,2); T(go(1),1); C(2,2); T(go(0),0); C(1,1);
F(1); T(go(2),1111); C(0,0); F(2); T(go(2),2222); C(1,1);
return h_done(); }
