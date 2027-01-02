#include <stdlib.h>
void*__real_malloc(size_t);void*__real_calloc(size_t,size_t);void*__real_aligned_alloc(size_t,size_t);
static int n;static int k(void){static int f=-2;if(f==-2){char*e=getenv("FAIL_AT");f=e?atoi(e):0;}return ++n==f;}
void*__wrap_malloc(size_t s){return k()?0:__real_malloc(s);}
void*__wrap_calloc(size_t a,size_t s){return k()?0:__real_calloc(a,s);}
void*__wrap_aligned_alloc(size_t a,size_t s){return k()?0:__real_aligned_alloc(a,s);}
