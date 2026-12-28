#define _GNU_SOURCE
#include <dlfcn.h>
#include <stdlib.h>
#include <errno.h>
#include <string.h>
#include <stdio.h>
#include <unistd.h>
extern void *__libc_malloc(size_t),*__libc_calloc(size_t,size_t),*__libc_realloc(void*,size_t);
static long n,at=-1;
static int no(void){ if(at==-1){at=-2;const char*e=getenv("FAILAT");at=e?atol(e):0;} ++n; if(at>0&&n==at){errno=ENOMEM;return 1;} return 0;}
void *malloc(size_t s){return no()?0:__libc_malloc(s);}
void *calloc(size_t a,size_t b){return no()?0:__libc_calloc(a,b);}
void *realloc(void*p,size_t s){return no()?0:__libc_realloc(p,s);}
__attribute__((destructor)) static void e(void){ if(getenv("FAILCOUNT")){char b[40];int k=snprintf(b,40,"\nALLOC %ld\n",n);(void)!write(2,b,k);} }
