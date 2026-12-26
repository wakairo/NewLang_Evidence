#include <stdint.h>
#include <stdlib.h>
#define JSMN_STATIC
#define jsmn_init c_init
#define jsmn_parse c_parse
#include "orig.h"
#undef jsmn_init
#undef jsmn_parse
void jsmn_init(jsmn_parser *p){c_init(p);}
int jsmn_parse(jsmn_parser *p, const char *js, const size_t len, jsmntok_t *t, const unsigned int n){
 if(!t) return c_parse(p,js,len,t,n);
 uint32_t *k=malloc((n+1)*4); int32_t *a=malloc((n+1)*12),*b=a+n+1,*c=b+n+1; jsmntok_t *h=calloc(n+1,sizeof*h);
 for(unsigned i=0;i<n;i++){k[i]=t[i].type;a[i]=t[i].start;b[i]=t[i].end;c[i]=t[i].size;}
 for(unsigned i=0;i<n;i++){h[i].type=k[i];h[i].start=a[i];h[i].end=b[i];h[i].size=c[i];}
 int r=c_parse(p,js,len,h,n);
 for(unsigned i=0;i<n;i++){k[i]=h[i].type;a[i]=h[i].start;b[i]=h[i].end;c[i]=h[i].size;}
 for(unsigned i=0;i<n;i++){t[i].type=k[i];t[i].start=a[i];t[i].end=b[i];t[i].size=c[i];}
 free(k);free(a);free(h);return r;}
