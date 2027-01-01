#include <stdio.h>
#include <stdlib.h>
static long nl_a,nl_f,nl_n; static void nl_rep(void){fprintf(stderr,"A%ld F%ld\n",nl_a,nl_f);}
__attribute__((constructor)) static void nl_i(void){const char*e=getenv("NLF");nl_n=e?atol(e):-1;atexit(nl_rep);}
static void*nl_m(size_t n){if(nl_n==0){nl_n=-1;return 0;}if(nl_n>0)--nl_n;void*p=malloc(n);if(p)++nl_a;return p;}
static void*nl_c(size_t k,size_t n){if(nl_n==0){nl_n=-1;return 0;}if(nl_n>0)--nl_n;void*p=calloc(k,n);if(p)++nl_a;return p;}
static void nl_fr(void*p){if(p)++nl_f;free(p);}
#define malloc nl_m
#define calloc nl_c
#define free nl_fr
