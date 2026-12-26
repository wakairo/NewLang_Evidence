#define _GNU_SOURCE
#include <dlfcn.h>
#include <stdlib.h>
#include <stdio.h>
static long n=0, at=-2; static int keep;
static int hit(void){ if(at==-2){ const char*e=getenv("FAIL_AT"); at=e?atol(e):-1; keep=getenv("FAIL_ON")!=NULL;} ++n; return at>0&&(n==at||(keep&&n>at)); }
extern void *__libc_malloc(size_t), *__libc_calloc(size_t,size_t), *__libc_realloc(void*,size_t);
void *malloc(size_t s){ return hit()?NULL:__libc_malloc(s);} void *calloc(size_t a,size_t b){ return hit()?NULL:__libc_calloc(a,b);} void *realloc(void*p,size_t s){ return hit()?NULL:__libc_realloc(p,s);}
__attribute__((destructor)) static void end(void){ if(getenv("COUNT")) fprintf(stderr,"@@%ld\n",n); }
