#include <stdio.h>
#include <stdlib.h>
void*__real_malloc(size_t);void __real_free(void*);static long n;static void*p[4096];static int a,l,L[4096];
static void __attribute__((destructor)) rep(void){fprintf(stderr,"%ld:",n);for(int i=0;i<l;i++)fprintf(stderr,"%d,",L[i]);for(int i=0;i<a;i++)if(p[i])fprintf(stderr,"LEAK%d",i);}
void*__wrap_malloc(size_t s){n++;long k=atol(getenv("FAILN"));int f=atoi(getenv("FAILAFTER"));if(k&&(f?n>=k:n==k))return 0;return p[a++]=__real_malloc(s);}
void __wrap_free(void*q){if(!q)return;for(int i=a;i--;)if(p[i]==q){p[i]=0;L[l++]=i;__real_free(q);return;}fprintf(stderr,"BADFREE");abort();}
