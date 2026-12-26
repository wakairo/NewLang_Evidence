#include "harness.h"
#include "unit.h"
#include "ext.h"
int main(void) {
uint16_t v[3] = {10,20,30};
T(go(NULL,0),-1); T(go(NULL,3),-1); T(go(v,0),-2); T(go(v,3),60); T(go(v+1,1),20);
return h_done(); }
