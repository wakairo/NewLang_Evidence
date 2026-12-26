#define _GNU_SOURCE
#include <dlfcn.h>
#include <stdlib.h>
#include <stdio.h>
#include <unistd.h>
#include <string.h>
static long n, at=-2; static void*(*m)(size_t),*(*c)(size_t,size_t),*(*r)(void*,size_t);
static char early[4096]; static size_t used;
static int hit(void){ if(at==-2){char*e=getenv("AT"); at=e?atol(e):-1;} ++n; return n==at; }
static void init(void){ m=dlsym(RTLD_NEXT,"malloc"); r=dlsym(RTLD_NEXT,"realloc"); c=dlsym(RTLD_NEXT,"calloc"); }
void*malloc(size_t s){ if(!m)init(); return hit()?0:m(s);}
void*realloc(void*p,size_t s){ if(!r)init(); return hit()?0:r(p,s);}
void*calloc(size_t a,size_t b){ if(!c){ void*p=early+used; used+=(a*b+15)&~15ul; if(!m){static int in; if(!in){in=1;init();}} return p;} return hit()?0:c(a,b);}
__attribute__((destructor)) static void end(void){ if(getenv("SHOW")){char b[32]; int k=snprintf(b,32,"%ld\n",n); if(write(2,b,k)){} } }
