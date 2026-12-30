#include <stdlib.h>
struct I{unsigned char*p,*r;};
int f(struct I*i){struct I w;w.p=calloc(32,1);if(!w.p)return 0;w.r=calloc(16,1);if(!w.r){free(w.p);return 0;}struct I o=*i;*i=w;free(o.r);return 1;}
