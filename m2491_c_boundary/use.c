#include <stdio.h>
#include <stdint.h>
#include <stdlib.h>
#include <stdbool.h>
#include <time.h>
bool pank_find(const uint8_t*,size_t,uint8_t); bool c_find(const uint8_t*,size_t,uint8_t);
static double now(void){struct timespec t;clock_gettime(CLOCK_MONOTONIC,&t);return t.tv_sec*1e9+t.tv_nsec;}
static double T(bool(*f)(const uint8_t*,size_t,uint8_t),const uint8_t*p,size_t n){double b=1e18;for(int r=0;r<31;r++){size_t k=n>1000?2000:200000;double t=now();unsigned s=0;for(size_t i=0;i<k;i++)s+=f(p,n,9);t=(now()-t)/k;if(s==12345)puts("");if(t<b)b=t;}return b;}
int main(void){uint8_t*a=malloc(4096);for(int i=0;i<4096;i++)a[i]=1;a[2]=7;
printf("%d %d %d %d\n",pank_find(a,4096,7),pank_find(a,2,7),pank_find(a,0,7),pank_find(NULL,0,7));
for(size_t n=8;n<=4096;n*=8)printf("n=%zu C=%.1fns pank=%.1fns again=%.1fns\n",n,T(c_find,a,n),T(pank_find,a,n),T(c_find,a,n));free(a);}
