#include "harness.h"
#include "unit.h"
#include "ext.h"
int main(void) {
T(go(0xAB,10),13); T(go(0x10,0),4);
return h_done(); }
