#include "p.h"
#include "bb.h"
#include <stdio.h>
int cfill(uint8_t*p,size_t n){int s=0;for(size_t i=0;i<n;i++){p[i]=(uint8_t)(i+1);s+=p[i];}return s;}
int main(void){printf("%d %d\n",go(4),go(0));}
