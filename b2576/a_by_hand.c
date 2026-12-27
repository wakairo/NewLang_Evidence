#include <stdint.h>
#include <stdlib.h>
#include <string.h>
static void *(*m)(size_t)=malloc; static void (*fr)(void*)=free; void set(void *(*a)(size_t),void(*b)(void*)){m=a;fr=b;}
uint8_t work(size_t k, uint8_t v);
uint8_t work(size_t k, uint8_t v){
 unsigned char *s=m(8); if(!s) return 0;
 uint8_t out; unsigned char *d=m(8);
 if(!d) out=1; else {
  for(size_t i=0;i<8;i++){s[i]=v;d[i]=v;}
  s[0]=v;s[1]=v;s[2]=v;s[3]=v;
  if(k<3){memmove(d,s,4);memmove(d+4,s,4);memmove(d+k,s,4);memmove(d+1,d,7);out=d[k+1];}else out=9;
  fr(d);}
 fr(s); return out;}
