#include "harness.h"
#include "unit.h"
#include "ext.h"
int main(void) {
const uint8_t d[9] = {3,2,10,20, 1,0, 7,4,1};
struct src s = {d,9,0}; uint32_t w = 5;
T(read_record(&s,10,&w),0); C(1,1); T(w,90);
T(read_record(&s,10,&w),0); C(0,0); T(w,0); w = 5;
T(read_record(&s,10,&w),-1); C(1,1); T(w,5);
T(read_record(&s,10,&w),1); C(0,0);
s.at = 0; T(read_record(&s,1,&w),-2); C(0,0);
s.at = 0; F(1); T(read_record(&s,10,&w),-3); C(0,0);
s.at = 8; T(read_record(&s,10,&w),-1); C(0,0);
return h_done(); }
