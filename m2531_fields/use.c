#include <stdio.h>
#include "out.h"
int main(void){ static state s = {.id=1}; s.x.have=2; s.window[3]=77; int a=state_step(&s,3), b=state_step(&s,16), c=state_step(&s,3); printf("%d %d %d have=%u\n",a,b,c,s.x.have); return !(a==77&&b==-2&&c==-1&&s.x.have==0); }
