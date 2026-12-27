#define _GNU_SOURCE
#include <dlfcn.h>
#include <stdlib.h>
#include <errno.h>
static long n=-1,c; static int init;
static int hit(void){ if(!init){init=1; const char*e=getenv("FAILN"); n=e?atol(e):-1;} return n>=0 && ++c==n; }
extern void*__libc_malloc(size_t);extern void*__libc_calloc(size_t,size_t);extern void*__libc_realloc(void*,size_t);
void*malloc(size_t s){ if(hit()){errno=ENOMEM;return 0;} return __libc_malloc(s);}
void*calloc(size_t a,size_t b){ if(hit()){errno=ENOMEM;return 0;} return __libc_calloc(a,b);}
void*realloc(void*p,size_t s){ if(hit()){errno=ENOMEM;return 0;} return __libc_realloc(p,s);}
__attribute__((destructor)) static void d(void){ if(getenv("COUNT")){ char b[32]; int l=0; long v=c; extern long write(int,const void*,unsigned long); do{b[31-l++]='0'+v%10;v/=10;}while(v); write(2,"\nN=",3); write(2,b+32-l,l); write(2,"\n",1);} }
