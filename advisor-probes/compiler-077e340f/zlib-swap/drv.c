#include <zlib.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
static double now(void){struct timespec t;clock_gettime(CLOCK_MONOTONIC,&t);return t.tv_sec+t.tv_nsec*1e-9;}
int main(void){ size_t n=8<<20; unsigned char *b=malloc(n),*c=malloc(compressBound(n)),*d=malloc(n); unsigned long s=1; for(size_t i=0;i<n;i++){ s=s*1103515245+12345; b[i]=(s>>16)&((i>>12)&1?255:7);} 
 unsigned long h=0; for(int i=0;i<200000;i++){ s=s*1103515245+12345; size_t o=(s>>8)%5000,l=(s>>20)%700; h=h*31+adler32(s&0xffffffff,b+o,l);} printf("digest %lx null %lx\n",h,adler32(5,0,0));
 uLongf cl=compressBound(n),dl=n; double t0=now(); int r=compress2(c,&cl,b,n,6); double t1=now(); int q=uncompress(d,&dl,c,cl); double t2=now(); printf("comp %d uncomp %d same %d clen %lu\n",r,q,!memcmp(b,d,n),cl);
 double best=9; for(int k=0;k<9;k++){double a=now(); volatile unsigned long x=adler32(1,b,n); double z=now()-a; if(z<best)best=z;} double bs=9; for(int k=0;k<9;k++){double a=now(); volatile unsigned long x=0; for(int i=0;i<100000;i++)x+=adler32(1,b+i,32); double z=now()-a; if(z<bs)bs=z;}
 fprintf(stderr,"compress %.3f uncompress %.4f adler8MB %.5f adler32B %.5f\n",t1-t0,t2-t1,best,bs); 
 c[cl-1]^=1; dl=n; printf("corrupt trailer -> %d\n",uncompress(d,&dl,c,cl)); }
