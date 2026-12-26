#include "harness.h"
#include "unit.h"
int main(void) {
T(push_three(5,60,700),765); C(2,2);
F(1); T(push_three(5,60,700),0); C(0,0);
F(2); T(push_three(5,60,700),2000005); C(1,1);
return h_done(); }
