#include <stdio.h>
#include <stdlib.h>
#include <time.h>
#include "zlib.h"
#include <stdint.h>
uint64_t pank_adler(uint64_t,const uint8_t*,size_t);
static double now(void){struct timespec t;clock_gettime(CLOCK_MONOTONIC,&t);return t.tv_sec*1e9+t.tv_nsec;}
int main(void){ static uint8_t b[70000]; uint64_t r=88172645463325252ULL; 
#define R (r^=r<<13,r^=r>>7,r^=r<<17,r)
 long bad=0,n=0; uint64_t sp[]={0,1,65520,65521,65535,0xfff00000,0xffff0000,0xffffffff,0xfff0fff0};
 for(int m=0;m<3;m++){ for(int i=0;i<70000;i++) b[i]=m==0?255:(uint8_t)R;
  for(size_t len=0;len<70000;len=len<300?len+1:len+R%997){ for(int k=0;k<12;k++){ uint64_t a=k<9?sp[k]:R; n++; if(adler32_z(a,b,len)!=pank_adler(a,b,len)) bad++; } } }
 printf("diff %ld/%ld\n",bad,n);
 size_t L[]={8,64,1000,16384}; volatile uint64_t sink=0;
 for(int q=0;q<4;q++){ double c[3],p[3]; long it=200000000/(L[q]+20)/4; for(int t=0;t<3;t++){ double x=now(); for(long i=0;i<it;i++) sink+=adler32_z(sink&0xffff,b,L[q]); c[t]=now()-x; x=now(); for(long i=0;i<it;i++) sink+=pank_adler(sink&0xffff,b,L[q]); p[t]=now()-x; }
  printf("len %zu C %.1fns Pank/C %.2f %.2f %.2f\n",L[q],c[1]/it,p[0]/c[0],p[1]/c[1],p[2]/c[2]); } }
