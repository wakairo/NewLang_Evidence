#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
void *__real_malloc(size_t); void __real_free(void *);
static struct { unsigned char *at; size_t size, name; } live[16];
static size_t made;
void *__wrap_malloc(size_t size){ const char *f=getenv("FAIL"); size_t n=++made;
  if(f&&strtoul(f,NULL,10)==n){printf("N%zu:%zu ",n,size);return NULL;}
  unsigned char*p=__real_malloc(size); memset(p,0,size); for(int i=0;i<16;i++) if(!live[i].at){live[i].at=p;live[i].size=size;live[i].name=n;break;}
  printf("A%zu:%zu ",n,size); return p;}
void __wrap_free(void*q){ for(int i=0;i<16;i++) if(q&&live[i].at==q){ printf("F%zu[",live[i].name);
   for(size_t k=0;k<live[i].size;){ uintptr_t w=0; int hit=0; if(k%8==0&&k+8<=live[i].size){memcpy(&w,live[i].at+k,8); for(int j=0;j<16;j++) if(live[j].at&&(uintptr_t)live[j].at==w){printf("@%zu ",live[j].name);hit=1;} }
      if(hit){k+=8;continue;} printf("%02x",live[i].at[k]); k++; }
   printf("] "); live[i].at=NULL; __real_free(q); return;} fputs("BAD\n",stderr); abort(); }
