#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <unistd.h>
static unsigned long long x; static size_t r(void){x^=x<<13;x^=x>>7;x^=x<<17;return x>>5;}
static int fa=-1,ac; void*__real_malloc(size_t); void*__wrap_malloc(size_t n){ if(n>1000000||(fa>=0&&ac++==fa)) return 0; return __real_malloc(n);}
void*__real_calloc(size_t,size_t); void*__wrap_calloc(size_t a,size_t n){ if(a>1000000||n>1000000||a*n>1000000||(fa>=0&&ac++==fa)) return 0; return __real_calloc(a,n);}
void*__real_aligned_alloc(size_t,size_t); void*__wrap_aligned_alloc(size_t a,size_t n){ if(n>1000000||(fa>=0&&ac++==fa)) return 0; return __real_aligned_alloc(a,n);}
static size_t L(void){return r()%7;}
static unsigned long long V(void){static const unsigned long long v[]={0,0,1,1,2,2,3,4,5,9,10,61,65,97,127,128,195,255,224,59,32,4294967295ull,9223372036854775807ull,18446744073709551615ull};return v[r()%24];}
