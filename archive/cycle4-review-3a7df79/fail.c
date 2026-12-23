#include <stdio.h>
#include <stdlib.h>
void *__libc_malloc(size_t); void *__libc_calloc(size_t,size_t); void *__libc_realloc(void*,size_t);
static long n,at=-2; static int hit(void){ if(at==-2){char*e=getenv("FAIL_AT"); at=e?atol(e):-1;} return ++n==at; }
void *malloc(size_t s){return hit()?0:__libc_malloc(s);} void *calloc(size_t a,size_t b){return hit()?0:__libc_calloc(a,b);} void *realloc(void*p,size_t s){return hit()?0:__libc_realloc(p,s);}
__attribute__((destructor)) static void d(void){ if(getenv("FAIL_COUNT")) fprintf(stderr,"N=%ld\n",n); }
