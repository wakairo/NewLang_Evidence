#include <stdlib.h>
#include <stdio.h>
void *__real_malloc(size_t); void __real_free(void*); static int l;
static void r(void){fprintf(stderr,"live=%d ",l);}
void *__wrap_malloc(size_t s){static int n,i; if(!i++)atexit(r); if(atoi(getenv("MASK"))>>n++&1)return 0; l++; return __real_malloc(s);}
void __wrap_free(void*p){if(p)l--; __real_free(p);}
