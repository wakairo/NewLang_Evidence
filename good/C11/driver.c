#include "harness.h"
#include "unit.h"
#include "ext.h"
int main(void) {
struct x_box p = {5,0}, q = {6,0};
T(same(&p,&p),1); T(same(&p,&q),2); T(into(&p,&q),11); TRAP(into(&p,&p));
return h_done(); }
