#include <stdlib.h>
#include <stdio.h>
void *__real_malloc(size_t);void __real_free(void*);static long n,a,f;static void*p[64];
static void rep(void){fprintf(stderr,"req=%ld alloc=%ld free=%ld\n",n,a,f);}
void *__wrap_malloc(size_t s){static int i;if(!i){i=1;atexit(rep);}n++;char*k=getenv("FAILN"),*m=getenv("FAILM");if(k&&(m?n>=atol(k):n==atol(k)))return 0;void*r=__real_malloc(s);p[a++]=r;return r;}
void __wrap_free(void*q){if(!q)return;for(int i=0;i<64;i++)if(p[i]==q){p[i]=0;f++;__real_free(q);return;}fprintf(stderr,"BADFREE\n");abort();}
