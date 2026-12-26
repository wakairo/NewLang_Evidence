#include "harness.h"
#include "unit.h"
#include "ext.h"
int main(void) {
T(go(false),false); T(x_count(),0); T(go(true),true); T(x_count(),1); T(go(true),false); T(x_count(),2);
return h_done(); }
