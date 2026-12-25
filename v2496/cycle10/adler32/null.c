#include <stdio.h>
#include <string.h>
#include "zlib.h"
int main(void){ static unsigned char b[6000]; for(int i=0;i<6000;i++) b[i]=(unsigned char)(i*7+3);
 uLong ad[]={0,1,0x11e60398UL,0xffffffffUL,0xfff0fff0UL,0x1234567811e60398UL};
 for(int k=0;k<6;k++){ printf("%016lx NULL0:%lx NULL5:%lx some0:%lx n1:%lx n15:%lx n16:%lx n5552:%lx n6000:%lx\n",ad[k],adler32(ad[k],NULL,0),adler32(ad[k],NULL,5),adler32(ad[k],b,0),adler32(ad[k],b,1),adler32(ad[k],b,15),adler32(ad[k],b,16),adler32(ad[k],b,5552),adler32(ad[k],b,6000)); }
 fflush(stdout); printf("%lx\n",adler32(1,NULL,1)); }
