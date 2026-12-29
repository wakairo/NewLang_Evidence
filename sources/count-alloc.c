#include <stdio.h>
#include <stdlib.h>
void *__real_malloc(size_t);void *__real_calloc(size_t,size_t);void *__real_realloc(void*,size_t);void *__real_aligned_alloc(size_t,size_t);void __real_free(void*);
static unsigned long a,f;
void *__wrap_malloc(size_t n){void*p=__real_malloc(n);if(p)a++;return p;}
void *__wrap_calloc(size_t n,size_t m){void*p=__real_calloc(n,m);if(p)a++;return p;}
void *__wrap_aligned_alloc(size_t n,size_t m){void*p=__real_aligned_alloc(n,m);if(p)a++;return p;}
void *__wrap_realloc(void*q,size_t n){void*p=__real_realloc(q,n);if(p&&!q)a++;return p;}
void __wrap_free(void*p){if(p)f++;__real_free(p);}
static void out(void){fprintf(stderr,"ALLOC=%lu FREE=%lu\n",a,f);}
__attribute__((constructor)) static void reg(void){atexit(out);}
