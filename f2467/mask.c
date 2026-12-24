#include <stdio.h>
#include <stdlib.h>
void *__real_malloc(size_t); void __real_free(void*); void *__wrap_malloc(size_t); void __wrap_free(void*);
static long n, live_n;
void *__wrap_malloc(size_t s){ const char *t=getenv("MASK"); long m=t?strtol(t,0,10):0; long i=n++; if(i<60 && (m>>i&1)) return NULL; ++live_n; return __real_malloc(s);} 
void __wrap_free(void*p){ --live_n; __real_free(p);} 
__attribute__((destructor)) static void fin(void){ if(live_n){ fprintf(stderr,"LEAK %ld\n",live_n);} }
