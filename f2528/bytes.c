#include "bytes.h"
#include <assert.h>
#include <stdio.h>
int main(void){ uint8_t t[256],s[16]; for(int i=0;i<256;i++)t[i]=(uint8_t)(i*7+3); for(int i=0;i<16;i++)s[i]=(uint8_t)(200+i);
 for(int i=0;i<256;i++){ assert(rt(i)==i&&tob(i)==i&&fromb(i)==i&&idx(i,t)==t[i]&&low(i,s)==s[i%16]); uint8_t w[2]={1,2}; put(w,2,(uint16_t)i); assert(w[0]==i&&w[1]==2); put(w,2,(uint16_t)(i+256)); assert(w[0]==i);
  for(int j=0;j<256;j++){ for(int c=0;c<2;c++) assert(arm(c,i,j)==(i<j?(c?i:j):i)); assert(less(i,j,t,100)==(j<100?(i<=j?t[i]:0):1)); } }
 uint8_t q[4]={255,255,1,0}; assert(sum(q,4)==511); puts("byte ok"); }
