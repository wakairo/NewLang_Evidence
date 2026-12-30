#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <time.h>
#include <string.h>
static unsigned long calls;
__attribute__((no_instrument_function)) void __cyg_profile_func_enter(void*a,void*b){calls++;}
__attribute__((no_instrument_function)) void __cyg_profile_func_exit(void*a,void*b){}
size_t run(const uint8_t*,size_t,size_t);
int main(void){ int S[]={100,1000,10000};
 for(int k=0;k<3;k++){int n=S[k]; char*b=malloc(64*n);size_t l=0;
  for(int i=0;i<n*2;i++) l+=sprintf(b+l,"10.0.0.1 GET /p%d 200 5\n",i%n);
  calls=0; clock_t t=clock(); size_t r=run((uint8_t*)b,l,(size_t)n*2); double ms=(clock()-t)*1000./CLOCKS_PER_SEC;
  printf("n=%d bytes=%zu paths=%zu calls=%lu ms=%.1f\n",n,l,r,calls,ms); free(b);} }
