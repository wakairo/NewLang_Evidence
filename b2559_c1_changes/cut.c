#include <stdio.h>
#include <string.h>
#include "picohttpparser.h"
static char s[700000],b[700000];
int main(void){size_t n=0;for(int i=0;i<100000;i++)n+=sprintf(s+n,"1\r\nA\r\n");n+=sprintf(s+n,"0\r\n");
size_t p[]={n,n/2+1,1000};for(int k=0;k<3;k++){struct phr_chunked_decoder d={0};size_t at=0;ssize_t r=-2;while(r==-2&&at<n){size_t z=p[k]<n-at?p[k]:n-at;memcpy(b,s+at,z);at+=z;r=phr_decode_chunked(&d,b,&z);}printf("pieces of %zu: %zd\n",p[k],r);}}
