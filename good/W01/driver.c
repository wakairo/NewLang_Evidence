#include "harness.h"
#include "unit.h"
#include "ext.h"
int main(void) {
struct cfg_table t = {0};
T(cfg_line(&t,"mode=fast car"),1); C(1,1); S(t.key,"mode"); S(t.val,"FAST");
T(cfg_line(&t,"x="),2); C(0,0); S(t.key,"x"); S(t.val,"");
T(cfg_line(&t,"nothing"),-1); C(0,0); T(cfg_line(&t,"=v"),-2); C(0,0);
F(1); T(cfg_line(&t,"a=b"),-3); C(0,0); T(t.n,2);
T(cfg_line(&t,"k=toolongvalue"),-7); C(1,1);
return h_done(); }
