#include "harness.h"
#include "unit.h"
#include "ext.h"
int main(void) {
struct x_box b = {100, 0};
T(go(&b,3),102); T(b.v,10); T(go(&b,-2),4);
return h_done(); }
