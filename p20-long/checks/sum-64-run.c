int printf(const char*,...);
#include "s64.h"
int main(void){unsigned bad=0;for(unsigned c=0;c<64;c++)for(unsigned a=0;a<70;a++){unsigned e=a>c?(c%2?c:a):c;bad+=run(c,a)!=e;}printf("bad %u\n",bad);}
