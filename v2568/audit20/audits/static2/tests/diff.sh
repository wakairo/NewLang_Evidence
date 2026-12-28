#!/bin/bash
# diff.sh X kinds : compare X and fixed/X on random inputs, exact-size heap buffers under ASan
cd /home/user/aud/static2
sed 's/\brun\b/run_a/' $1/shelf.c > tmp/a_$1.c; sed 's/\brun\b/run_b/' fixed/$1/shelf.c > tmp/b_$1.c
sed -i 's/"run_[ab].h"/"run.h"/' tmp/a_$1.c tmp/b_$1.c
cat > tmp/d_$1.c <<EOF
#include "run.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
int run_a(const uint8_t*,size_t,uint8_t*,size_t,size_t*);int run_b(const uint8_t*,size_t,uint8_t*,size_t,size_t*);
int main(void){const char k[]="$2";long c[6]={0};srand(7);for(int t=0;t<300000;t++){uint8_t b[400];size_t n=0;int m=rand()%14;
for(int j=0;j<m;j++){b[n++]=rand()%60?k[rand()%(sizeof k-1)]:(uint8_t)rand();size_t z=rand()%40?rand()%3:rand()%9;b[n++]=0;b[n++]=z;size_t w=z+(rand()%60?0:rand()%4);for(size_t q=0;q<w;q++)b[n++]=rand()%9?'a'+rand()%2:rand();}
if(n&&rand()%8==0)n-=rand()%(n<4?n:4);size_t cap=rand()%3?rand()%60:300;
uint8_t*i1=malloc(n),*o1=calloc(cap,1),*o2=calloc(cap,1);memcpy(i1,b,n);size_t u1=7,u2=7;
int r1=run_a(i1,n,o1,cap,&u1),r2=run_b(i1,n,o2,cap,&u2);c[r1]++;
if(r1!=r2||u1!=u2||memcmp(o1,o2,u1)){printf("DIFF t=%d r %d %d u %zu %zu cap %zu in ",t,r1,r2,u1,u2,cap);for(size_t q=0;q<n;q++)printf("%02x",b[q]);puts("");return 1;}
free(i1);free(o1);free(o2);}printf("same; codes 0:%ld 1:%ld 2:%ld 3:%ld\n",c[0],c[1],c[2],c[3]);}
EOF
gcc -g -O1 -fsanitize=address,undefined -I$1 tmp/d_$1.c tmp/a_$1.c tmp/b_$1.c -o tmp/d_$1 && tmp/d_$1 2>&1 | head -12
