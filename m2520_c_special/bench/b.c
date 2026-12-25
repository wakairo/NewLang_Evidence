#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include <stdio.h>
#include <stdbool.h>
#include <time.h>
typedef struct{uint32_t*p;size_t cap,filled;}P;
static inline P mk(size_t n){P r={malloc(n*4),n,0};if(!r.p)abort();return r;}
static bool push(P*const w,uint32_t v){if(w->filled<w->cap){w->p[w->filled]=v;w->filled+=1;return true;}return false;}
#define NI __attribute__((noinline))
NI uint32_t* c_map(const uint32_t*b,size_t n){uint32_t*a=malloc(n*4);if(!a)abort();for(size_t i=0;i<n;i++)a[i]=b[i]*3u+7u;return a;}
NI uint32_t* c_map2(const uint32_t*b,size_t n){uint32_t*a=malloc(n*4);if(!a)abort();for(size_t i=0;i<n;i++)a[i]=b[i]*3u+7u;return a;}
NI uint32_t* z_map(const uint32_t*b,size_t n){uint32_t*a=malloc(n*4);if(!a)abort();memset(a,0,n*4);__asm__("":"+r"(a)::"memory");for(size_t i=0;i<n;i++)a[i]=b[i]*3u+7u;return a;}
NI uint32_t* p_map(const uint32_t*b,size_t n){P w=mk(n);for(size_t i=0;i<n;i++){if(!push(&w,b[i]*3u+7u))break;}if(w.filled<w.cap)memset(w.p+w.filled,0,(w.cap-w.filled)*4);return w.p;}
NI uint32_t* wa_map(const uint32_t*b,size_t n){P w=mk(n);for(size_t i=0;i<n;i++){w.p[i]=b[i]*3u+7u;}w.filled=n;return w.p;}
NI uint32_t* c_cp(const uint32_t*b,size_t n){uint32_t*a=malloc(n*4);if(!a)abort();memcpy(a,b,n*4);return a;}
NI uint32_t* z_cp(const uint32_t*b,size_t n){uint32_t*a=malloc(n*4);if(!a)abort();memset(a,0,n*4);__asm__("":"+r"(a)::"memory");memcpy(a,b,n*4);return a;}
NI uint32_t* p_cp(const uint32_t*b,size_t n){P w=mk(n);if(n<=w.cap-w.filled){if(n)memcpy(w.p+w.filled,b,n*4);w.filled+=n;}if(w.filled<w.cap)memset(w.p+w.filled,0,(w.cap-w.filled)*4);return w.p;}
typedef uint32_t*(*F)(const uint32_t*,size_t);
static double now(void){struct timespec t;clock_gettime(CLOCK_MONOTONIC,&t);return t.tv_sec*1e9+t.tv_nsec;}
int main(void){F f[]={c_map,c_map2,z_map,p_map,wa_map,c_cp,z_cp,p_cp};const char*nm[]={"C","C again","zero+loop","push loop","write_at+set","C memcpy","zero+copy","append"};
 size_t ns[]={16,1024,16384,262144,4194304};
 for(int k=0;k<5;k++){size_t n=ns[k];uint32_t*b=malloc(n*4);for(size_t i=0;i<n;i++)b[i]=i;double best[8];for(int j=0;j<8;j++)best[j]=1e30;
  int in=n<1000?20000:n<20000?300:n<300000?20:2;
  for(int r=0;r<41;r++)for(int j0=0;j0<8;j0++){int j=(j0+r)%8;uint32_t s=0;free(f[j](b,n));double t=now();for(int q=0;q<in;q++){uint32_t*a=f[j](b,n);s+=a[n/2];free(a);}t=(now()-t)/in;__asm__(""::"r"(s));if(t<best[j])best[j]=t;}
  printf("%8zu bytes:",n*4);for(int j=0;j<8;j++)printf(" %s %.2f",nm[j],best[j]/best[j<5?0:5]);puts("");free(b);}
}
