#include <stdio.h>
#include <stdlib.h>
#include <time.h>
typedef unsigned char u8;
void c_dup(const u8*,size_t);void fill_dup(const u8*,size_t);void calloc_dup(const u8*,size_t);
void grow_realloc(const u8*,size_t,size_t);void grow_copy(const u8*,size_t,size_t,int);
static double now(){struct timespec t;clock_gettime(CLOCK_MONOTONIC,&t);return t.tv_sec*1e9+t.tv_nsec;}
void pre_dup(const u8*,size_t);void grow_pre(const u8*,size_t,size_t);void c_map(const u8*,size_t);void fill_map(const u8*,size_t);void push_map(const u8*,size_t);void c_big(const u8*,size_t);void fill_big(const u8*,size_t);void calloc_big(const u8*,size_t);
typedef void(*F)(const u8*,size_t);static u8 s[1<<24];
static size_t CH;static void gr(const u8*a,size_t n){grow_realloc(a,n,CH);}static void gc(const u8*a,size_t n){grow_copy(a,n,CH,0);}static void gp(const u8*a,size_t n){grow_pre(a,n,CH);}
static void run(const char*nm,size_t n,size_t k,int m,F*f,const char**l){double b[8];for(int i=0;i<m;i++)b[i]=1e18;
for(int r=0;r<41;r++)for(int i=0;i<m;i++){double t=now();for(size_t q=0;q<k;q++)f[i](s,n);t=(now()-t)/k;if(r&&t<b[i])b[i]=t;}
printf("%s n=%zu %s=%.0fns",nm,n,l[0],b[0]);for(int i=1;i<m;i++)printf(" %s=%.2f",l[i],b[i]/b[0]);puts("");fflush(stdout);}
int main(){for(size_t i=0;i<sizeof s;i++)s[i]=i*7;size_t N[]={64,4096,65536,1<<20,1<<24};
for(int j=0;j<5;j++){size_t n=N[j],k=n<65536?4000:n<(1<<20)?300:n<(1<<24)?20:1;
run("copy",n,k,5,(F[]){c_dup,fill_dup,calloc_dup,pre_dup,c_dup},(const char*[]){"C","zero","calloc","prefix","again"});
run("map ",n,k,4,(F[]){c_map,fill_map,push_map,c_map},(const char*[]){"C","zero","push","again"});
if(n>64)run("use1K",n,k,3,(F[]){c_big,fill_big,calloc_big},(const char*[]){"C","zero","calloc"});}
for(CH=16;CH<=256;CH*=16)for(int j=1;j<4;j++){printf("chunk=%zu ",CH);run("grow",N[j],j==3?6:60,4,(F[]){gr,gc,gp,gr},(const char*[]){"realloc","zero","prefix","again"});}}
