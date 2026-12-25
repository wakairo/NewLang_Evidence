#include <stdint.h>
#include <stddef.h>
void z(uint32_t*d,size_t n){for(size_t i=0;i<n;i++)d[i]=0;}
void cp(uint32_t*d,const uint32_t*s,size_t n){for(size_t i=0;i<n;i++)d[i]=s[i];}
uint32_t le(const uint8_t*p){return (uint32_t)p[0]|(uint32_t)p[1]<<8|(uint32_t)p[2]<<16|(uint32_t)p[3]<<24;}
uint32_t lp(const uint8_t*p){return (uint32_t)p[0]+((uint32_t)p[1]<<8)+((uint32_t)p[2]<<16)+((uint32_t)p[3]<<24);}
uint32_t rot(uint32_t x,uint32_t n){return n==0?x:(x<<n)|(x>>(32-n));}
uint32_t md(uint32_t x){return x%256;}
