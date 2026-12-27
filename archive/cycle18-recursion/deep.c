#include "a3_glob.h"
#include "d3_islands.h"
#include "e1_sort.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
int main(int c,char**v){ int k=atoi(v[1]); size_t n=strtoul(v[2],0,10);
 if(k==0){ uint8_t*b=malloc(n*n); memset(b,'1',n*n); printf("%zu\n",(size_t)islands(b,n*n,n)); }
 if(k==1){ int32_t*a=malloc(n*4); for(size_t i=0;i<n;i++)a[i]=7; quick_sort(a,n); puts("sorted"); }
 if(k==2){ int32_t*a=malloc(n*4); srand(1); for(size_t i=0;i<n;i++)a[i]=rand(); quick_sort(a,n); puts("sorted"); }
 if(k==3){ uint8_t*a=malloc(n); memset(a,'a',n); uint8_t p[]="*b"; printf("%d\n",glob(p,2,a,n)); }
 if(k==4){ uint8_t*a=malloc(n); memset(a,'a',n); printf("%d\n",glob(a,n,a,n)); } return 0; }
