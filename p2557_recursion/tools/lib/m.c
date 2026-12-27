#include "lib.h"
#include "note.h"
#include <stdio.h>
#include <stdlib.h>
static int k; uint32_t note(uint32_t x){k++; return x;}
int main(int c,char**v){ uint8_t a[4]={1,2,3,4},b[3]; if(run(a,4,b,3)!=5||b[2]!=3||k!=4) return 1; if (run(a,4,a,4)!=5) return 4; if(again(9)!=1)return 2; if(c>1) printf("%u\n",again(atoi(v[1]))); return 0;}
