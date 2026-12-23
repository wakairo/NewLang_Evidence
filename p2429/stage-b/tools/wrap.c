#include <stdlib.h>
void*__real_malloc(size_t);
static int n;
void*__wrap_malloc(size_t s){const char*k=getenv("K");return k&&atoi(k)==++n?0:__real_malloc(s);}
