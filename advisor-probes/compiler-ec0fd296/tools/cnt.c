#include <stdio.h>
#include <stdlib.h>
static long a,f;
void*__real_malloc(size_t);void*__wrap_malloc(size_t n){void*p=__real_malloc(n);a+=!!p;return p;}
void*__real_calloc(size_t,size_t);void*__wrap_calloc(size_t m,size_t n){void*p=__real_calloc(m,n);a+=!!p;return p;}
void*__real_aligned_alloc(size_t,size_t);void*__wrap_aligned_alloc(size_t m,size_t n){void*p=__real_aligned_alloc(m,n);a+=!!p;return p;}
void __real_free(void*);void __wrap_free(void*p){f+=!!p;__real_free(p);}
__attribute__((destructor))static void d(void){fprintf(stderr,"alloc %ld free %ld\n",a,f);}
