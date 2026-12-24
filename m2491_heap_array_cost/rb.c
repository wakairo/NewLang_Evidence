#include <stdio.h>
#include <stdint.h>
#include <stddef.h>
#include <time.h>
typedef uint32_t u32;typedef void(*F)(const u32*,size_t);
#define D(x) void x(const u32*,size_t);
D(c_scatter)D(z_scatter)D(u_scatter)D(ug_scatter)D(c_grow)D(copy_grow)D(raw_grow)D(rs_grow)
u32 c_tab(const u32*,size_t);u32 z_tab(const u32*,size_t);u32 u_tab(const u32*,size_t);
static volatile u32 g;static void ct(const u32*s,size_t n){g=c_tab(s,n);}static void zt(const u32*s,size_t n){g=z_tab(s,n);}static void ut(const u32*s,size_t n){g=u_tab(s,n);}
static u32 s[1<<22];
static double now(void){struct timespec t;clock_gettime(CLOCK_MONOTONIC,&t);return t.tv_sec*1e9+t.tv_nsec;}
static void run(const char*nm,size_t n,int m,F*f,const char**l){double b[8];for(int i=0;i<m;i++)b[i]=1e18;size_t k=n>=1<<20?1:n>=1<<16?10:300;
for(int r=0;r<41;r++)for(int i=0;i<m;i++){double t=now();for(size_t q=0;q<k;q++)f[i](s,n);t=(now()-t)/k;if(r&&t<b[i])b[i]=t;}
printf("%s bytes=%zu C=%.0fns",nm,n*4,b[0]);for(int i=1;i<m;i++)printf(" %s=%.2f",l[i],b[i]/b[0]);puts("");fflush(stdout);}
int main(void){for(size_t i=0;i<1<<22;i++)s[i]=i*7;size_t z[]={1<<10,1<<14,1<<18,1<<22};
if(c_tab(s,1024)!=u_tab(s,1024))return 1;
for(int j=0;j<4;j++){run("scatter",z[j],5,(F[]){c_scatter,z_scatter,u_scatter,ug_scatter,c_scatter},(const char*[]){"","zero","write_at","write_at+test","again"});
run("table",z[j],4,(F[]){ct,zt,ut,ct},(const char*[]){"","zero","write_at/read_at","again"});
run("grow",z[j],5,(F[]){c_grow,copy_grow,raw_grow,rs_grow,c_grow},(const char*[]){"","prefix","raw-copy","resize","again"});}}
