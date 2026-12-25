#include <stdint.h>
#include <stddef.h>
#include <stdbool.h>
bool c_find(const uint8_t*,size_t,uint8_t);
bool c_find(const uint8_t*p,size_t n,uint8_t x){for(size_t i=0;i<n;i++)if(p[i]==x)return true;return false;}
