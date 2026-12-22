#include <stdlib.h>
#include <stdio.h>
static int live; void*__real_malloc(size_t); void __real_free(void*);
void*__wrap_malloc(size_t n){ if(getenv("F")) return 0; live++; return __real_malloc(n);} void __wrap_free(void*p){ if(p) live--; __real_free(p);}
__attribute__((destructor)) static void e(void){ if(live){ fputs("LEAK\n",stderr);} }
