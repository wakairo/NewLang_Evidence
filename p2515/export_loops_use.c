#include <stdio.h>
#include "ex.h"
int main(void){ uint8_t a[]="x%by%b%", d[8]={0}, s[]={1,2,0,0}; size_t bad=0;
 for(size_t n=0;n<=9;++n) { size_t r=marks(a,7,n), want= n>7?0: n<=2?0: n<=5?1:2; if(r!=want){printf("marks %zu %zu want %zu\n",n,r,want);bad++;} }
 for(size_t n=0;n<=5;++n) { size_t r=tail(d,8,s,4,n), want=n>4?0:n>2?2:n; if(r!=want){printf("tail %zu %zu\n",n,r);bad++;} }
 printf("bad %zu d %d %d %d\n",bad,d[0],d[1],d[2]); return bad!=0; }
