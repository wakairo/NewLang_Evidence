#include <stdio.h>
#include <stdlib.h>
__attribute__((noinline)) unsigned f(unsigned n){volatile unsigned char b[64];b[0]=n;return n?f(n-1)+b[0]:0;}
int main(int c,char**v){printf("%u\n",f(strtoul(v[1],0,0)));}
