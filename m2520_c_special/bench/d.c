#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include <stdio.h>
#include <stdbool.h>
#include <time.h>
#define NI __attribute__((noinline))
#define GEN(T,S) \
typedef struct{T*p;size_t cap,filled;}P##S;\
static bool push##S(P##S*const w,T v){if(w->filled<w->cap){w->p[w->filled]=v;w->filled+=1;return true;}return false;}\
NI void c##S(P##S*w,const T*b,size_t n){if(n>w->cap-w->filled)return;T*a=w->p+w->filled;for(size_t i=0;i<n;i++)a[i]=(T)(b[i]*3u+7u);w->filled+=n;}\
NI void d##S(P##S*w,const T*b,size_t n){if(n>w->cap-w->filled)return;T*a=w->p+w->filled;for(size_t i=0;i<n;i++)a[i]=(T)(b[i]*3u+7u);w->filled+=n;}\
NI void p##S(P##S*w,const T*b,size_t n){for(size_t i=0;i<n;i++)if(!push##S(w,(T)(b[i]*3u+7u)))return;}\
NI void l##S(P##S*w,const T*b,size_t n){P##S q=*w;for(size_t i=0;i<n;i++)if(!push##S(&q,(T)(b[i]*3u+7u)))break;*w=q;}\
NI void w##S(P##S*w,const T*b,size_t n){size_t at=w->filled;if(n>w->cap-at)return;for(size_t i=0;i<n;i++)w->p[at+i]=(T)(b[i]*3u+7u);w->filled=at+n;}\
NI void h##S(P##S*w,const T*b,size_t n){T*const p=w->p;const size_t cap=w->cap;size_t at=w->filled;if(n>cap-at)return;for(size_t i=0;i<n;i++){size_t k=at+i;if(k<cap)p[k]=(T)(b[i]*3u+7u);else return;}w->filled=at+n;}\
NI void f##S(P##S*w,const T*b,size_t n){const size_t at=w->filled;if(n<=w->cap-at){T*const a=w->p+at;for(size_t i=0;i<n;i++){a[i]=(T)(b[i]*3u+7u);}w->filled=at+n;}}\
NI void x##S(P##S*w,const T*b,size_t n){T*a=w->p;size_t k=w->filled,cap=w->cap;for(size_t i=0;i<n;i++)if(b[i]&1){if(k==cap)break;a[k++]=b[i];}w->filled=k;}\
NI void y##S(P##S*w,const T*b,size_t n){for(size_t i=0;i<n;i++)if(b[i]&1)if(!push##S(w,b[i]))return;}\
NI void z##S(P##S*w,const T*b,size_t n){T*const p=w->p;const size_t cap=w->cap;for(size_t i=0;i<n;i++)if(b[i]&1){if(w->filled<cap){p[w->filled]=b[i];w->filled+=1;}else return;}}\
static void run##S(void){void(*f[])(P##S*,const T*,size_t)={c##S,d##S,p##S,l##S,w##S,h##S,f##S,x##S,y##S,z##S};const char*nm[]={"C","again","push via ref","push, owner local","write_at+set","write_at hoisted","fill_next","| filter C","filter push via ref","filter push hoisted"};\
 size_t ns[]={64,4096,262144};for(int k=0;k<3;k++){size_t n=ns[k];T*b=malloc(n*sizeof(T));{uint32_t x=1;for(size_t i=0;i<n;i++){x=x*1103515245u+12345u;b[i]=(T)(x>>16);}}P##S w={malloc(n*sizeof(T)),n,0};double best[10]={1e30,1e30,1e30,1e30,1e30,1e30,1e30,1e30,1e30,1e30};int in=n<100?20000:n<9000?500:10;\
 for(int r=0;r<41;r++)for(int j0=0;j0<10;j0++){int j=(j0+r)%10;double t=now();for(int q=0;q<in;q++){w.filled=0;f[j](&w,b,n);__asm__("":::"memory");}t=(now()-t)/in;if(t<best[j])best[j]=t;}\
 printf(#T" n=%zu:",n);for(int j=0;j<10;j++)printf("  %s %.2f",nm[j],best[j]/best[j<7?0:7]);puts("");}}
static double now(void){struct timespec t;clock_gettime(CLOCK_MONOTONIC,&t);return t.tv_sec*1e9+t.tv_nsec;}
GEN(uint32_t,4) GEN(uint8_t,1)
int main(void){run4();run1();}
