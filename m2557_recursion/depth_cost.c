#include <stdio.h>
#include <stdlib.h>
#include <time.h>
#include <stdint.h>
typedef struct N{struct N*l,*r;uint64_t v;}N;
static unsigned depth; enum{LIM=100000};
#define NI __attribute__((noinline))
NI uint64_t s0(const N*n){return n?s0(n->l)+s0(n->r)+n->v:0;}
NI uint64_t s1(const N*n){if(++depth>LIM)abort();uint64_t x=n?s1(n->l)+s1(n->r)+n->v:0;--depth;return x;}
NI uint64_t s2(const N*n,unsigned d){if(d==0)abort();return n?s2(n->l,d-1)+s2(n->r,d-1)+n->v:0;}
NI uint64_t f0(unsigned n){return n<2?n:f0(n-1)+f0(n-2);}
NI uint64_t f1(unsigned n){if(++depth>LIM)abort();uint64_t x=n<2?n:f1(n-1)+f1(n-2);--depth;return x;}
NI uint64_t f2(unsigned n,unsigned d){if(d==0)abort();return n<2?n:f2(n-1,d-1)+f2(n-2,d-1);}
static double now(void){struct timespec t;clock_gettime(CLOCK_MONOTONIC,&t);return t.tv_sec+t.tv_nsec*1e-9;}
static N*mk(int d){if(!d)return 0;N*n=malloc(sizeof*n);n->v=d;n->l=mk(d-1);n->r=mk(d-1);return n;}
#define T(e) ({double b=1e9;volatile uint64_t k;for(int i=0;i<9;i++){double t=now();k=(e);t=now()-t;if(t<b)b=t;}(void)k;b*1e3;})
int main(void){volatile unsigned n=34;volatile unsigned L=LIM;N*root=mk(18);
printf("木の合計 ms: 素 %.2f / 全体の数え %.2f / 引数で渡す %.2f\n",T(({uint64_t a=0;for(int j=0;j<10;j++)a+=s0(root);a;})),T(({uint64_t a=0;for(int j=0;j<10;j++)a+=s1(root);a;})),T(({uint64_t a=0;for(int j=0;j<10;j++)a+=s2(root,L);a;})));
printf("fib(34) ms: 素 %.2f / 全体の数え %.2f / 引数で渡す %.2f\n",T(f0(n)),T(f1(n)),T(f2(n,L)));}
