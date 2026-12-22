#include <stdio.h>
#include <stdlib.h>
void *__real_malloc(size_t); void __real_free(void*);
static void*p[64]; static int n; static unsigned m; static int in;
void *__wrap_malloc(size_t s){ if(!in){in=1;m=(unsigned)atoi(getenv("MASK"));} int i=n++; if(m>>i&1u){fprintf(stderr,"F%d ",i);return 0;} p[i]=__real_malloc(s); fprintf(stderr,"A%d ",i); return p[i];}
void __wrap_free(void*q){ for(int i=n-1;i>=0;i--) if(q&&p[i]==q){p[i]=0;fprintf(stderr,"D%d ",i);__real_free(q);return;} fprintf(stderr,"BAD ");}
