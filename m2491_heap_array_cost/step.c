/* One doubling step at a time: what does realloc do that malloc+memcpy+free cannot?
   mode 0: nothing sits behind the buffer; mode 1: another live block is allocated right after it. */
#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <time.h>
#include <malloc.h>
#include <sys/resource.h>
#define N __attribute__((noinline))
N void sink(void*p){__asm__ volatile(""::"r"(p):"memory");}
static double now(void){struct timespec t;clock_gettime(CLOCK_MONOTONIC,&t);return t.tv_sec*1e9+t.tv_nsec;}
static long pf(void){struct rusage r;getrusage(RUSAGE_SELF,&r);return r.ru_minflt;}
N void*grow_r(void*p,size_t o,size_t n){(void)o;return realloc(p,n);}
N void*grow_c(void*p,size_t o,size_t n){void*q=malloc(n);if(!q)abort();memcpy(q,p,o);free(p);return q;}
int main(int c,char**v){int fixed=c>1&&atoi(v[1]);if(fixed)mallopt(M_MMAP_THRESHOLD,128*1024);
size_t S[]={64,1024,16384,65536,262144,1<<20,4<<20,16<<20};
for(int mode=0;mode<2;mode++)for(int j=0;j<8;j++){size_t o=S[j];double b[2]={1e18,1e18};int same[2]={0,0},is_map=0;long f[2]={0,0};int R=o>=1<<20?31:301;
for(int r=0;r<R;r++)for(int k=0;k<2;k++){char*p=malloc(o);memset(p,1,o);void*blk=mode?malloc(1500):0;sink(p);sink(blk);uintptr_t a=(uintptr_t)p;long f0=pf();double t=now();
char*q=(k?grow_c:grow_r)(p,o,2*o);sink(q);memset(q+o,2,o);sink(q);t=now()-t;long f1=pf();if(!q)abort();if(r){if(t<b[k])b[k]=t;same[k]+=(uintptr_t)q==a;f[k]+=f1-f0;}
is_map=((size_t*)q)[-1]&2?1:0;free(q);/* blk is leaked on purpose */}
printf("%s %8zu->%8zu realloc=%.0fns copy=%.0fns ratio=%.2f same_addr=%d%%/%d%% faults=%ld/%ld mmapped=%d\n",mode?"blocked":"free   ",o,2*o,b[0],b[1],b[1]/b[0],same[0]*100/(R-1),same[1]*100/(R-1),f[0]/(R-1),f[1]/(R-1),is_map);}
}
