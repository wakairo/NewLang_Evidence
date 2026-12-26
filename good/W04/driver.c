#include "harness.h"
#include "unit.h"
#include "ext.h"
int main(void) {
int32_t v[5] = {9,-4,7,0,3};
T(sample_stats(v,5),0); C(1,1); T(st[0],3); T(st[1],-4); T(st[2],9); T(v[0],9);
T(sample_stats(v,1),0); C(1,1); T(st[0],9);
T(sample_stats(v,0),-1); C(0,0);
F(1); T(sample_stats(v,5),-2); C(0,0);
return h_done(); }
