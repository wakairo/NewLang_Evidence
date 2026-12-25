#include "lib.c"
#include <stdio.h>
#include <string.h>
#include <stdbool.h>
_Noreturn static void stop(const char *f,const char *a,int why){fprintf(stderr,"%s: %s: %d\n",f,a,why);abort();}
static uintptr_t range(const char*f,const char*a,const void*p,size_t n,size_t size,size_t align){
  if(n>(size_t)PTRDIFF_MAX/size) stop(f,a,2);
  if(size&&n>(UINTPTR_MAX-(uintptr_t)p)/size) stop(f,a,3);
  if(n&&(uintptr_t)p%align) stop(f,a,5);
  return (uintptr_t)p+n*size;}
static bool meet(uintptr_t a,uintptr_t ae,uintptr_t b,uintptr_t be){return a<ae&&b<be&&a<be&&b<ae;}
uint8_t cfg_value_kind(const char *value){
  nl_type_13 v; memset(&v,0,sizeof v); v.tag=1;
  if(value){v.tag=2;v.some.data=(const uint8_t*)value;v.some.length=strlen(value);}
  return nl_fn_11(v);}
bool cfg_find(const uint8_t *text,size_t text_len,uint8_t x,size_t *out){
  if(!text) stop("cfg_find","text",1);
  if(!out) stop("cfg_find","out",1);
  uintptr_t te=range("cfg_find","text",text,text_len,1,1), oe=range("cfg_find","out",out,1,sizeof *out,_Alignof(size_t));
  if(meet((uintptr_t)text,te,(uintptr_t)out,oe)) stop("cfg_find","text/out",4);
  return nl_fn_10((nl_read_span_type_6){text,text_len},x,out);}
int32_t table_at(const bool *t,const int32_t *d,int32_t std){
  if(!t) stop("table_at","t",1); range("table_at","t",t,4,1,1);
  nl_type_11 o; memset(&o,0,sizeof o); o.tag=1; if(d){range("table_at","d",d,1,sizeof *d,_Alignof(int32_t));o.tag=2;o.some=*d;}
  return nl_fn_13((const nl_type_14*)t,o,std);}
