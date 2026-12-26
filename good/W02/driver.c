#include "harness.h"
#include "unit.h"
#include "ext.h"
int main(void) {
uint8_t b[201] = {1,2,3};
port_t p = {0};
T(port_send(&p,b,3),10); C(1,1); T(p.n,5); T(p.last[0],3); T(p.last[1],1); T(p.last[3],3); T(p.last[4],6);
p.busy = 1; T(port_send(&p,b,3),11); C(1,1);
p.busy = 2; T(port_send(&p,b,3),-3); C(1,1);
p.dead = 1; T(port_send(&p,b,3),42); C(1,1); p.dead = 0;
T(port_send(&p,b,0),10); C(1,1); T(p.n,2); T(p.last[0],0); T(p.last[1],0);
T(port_send(&p,b,201),-1); C(0,0);
F(1); T(port_send(&p,b,3),-2); C(0,0);
return h_done(); }
