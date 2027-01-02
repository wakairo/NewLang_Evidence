#include <stdlib.h>
#include <stdio.h>
#include <string.h>
static void *shim_p[100000]; static int shim_n; static int shim_fail=-2;
static inline int shim_bad(void){ if(shim_fail==-2){const char*e=getenv("FAILAT"); shim_fail=e?atoi(e):-1;} return shim_n==shim_fail; }
static inline void *shim_put(void*p,size_t a,size_t n){ dprintf(2,"alloc %d %zu %zu%s\n",shim_n,a,n,p?"":" fails"); shim_p[shim_n++]=p; return p; }
static void *shim_malloc(size_t n){ return shim_put(shim_bad()?0:malloc(n),0,n); }
static void *shim_calloc(size_t a,size_t n){ return shim_put(shim_bad()?0:calloc(a,n),0,a*n); }
static void *shim_aligned(size_t a,size_t n){ return shim_put(shim_bad()?0:aligned_alloc(a,n),a,n); }
static void shim_free(void*p){ int k=-1; for(int i=shim_n;i-->0;) if(p&&shim_p[i]==p){k=i;shim_p[i]=0;break;} dprintf(2,"free %d\n",k); free(p); }
#define malloc shim_malloc
#define calloc shim_calloc
#define aligned_alloc shim_aligned
#define free shim_free
