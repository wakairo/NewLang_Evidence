#include <stdio.h>
#include <stdlib.h>
#include <string.h>
void *__real_malloc(size_t); void __real_free(void *); void *__wrap_malloc(size_t); void __wrap_free(void *);
static struct { unsigned char *p; size_t n; int live; } b[64]; static int n;
static void dump(void){ for(int i=0;i<n;++i){ if(!b[i].live||(b[i].n!=24&&b[i].n!=56))continue; printf(" [%d",i+1);
  size_t links=(b[i].n-8)/16; for(size_t k=0;k<links;++k){unsigned char t=b[i].p[k*16]; void*q; memcpy(&q,b[i].p+k*16+8,8); if(t==SOME){int w=0;for(int j=0;j<n;++j)if(b[j].p==q)w=j+1;printf(" ->%d",w);}else printf(t==SOME-1?" none":" raw");}
  printf(" v%d]",b[i].p[links*16]);} puts("");}
void *__wrap_malloc(size_t s){ const char*f=getenv("P2429_FAIL"); printf("A%d",n+1); dump(); ++n; b[n-1].n=s; if(f&&atoi(f)==n){b[n-1].p=0;puts("fail");return NULL;} b[n-1].p=__real_malloc(s); memset(b[n-1].p,0xEE,s); b[n-1].live=1; return b[n-1].p; }
void __wrap_free(void*p){ int i=0; while(i<n&&!(b[i].live&&b[i].p==p))++i; if(i==n)abort(); printf("F%d",i+1); dump(); b[i].live=0; }
