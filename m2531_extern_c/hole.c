/* Handwritten C standing in for generated code; shows what the promises must exclude.
   Every declaration here passes the header check. */
#include <stdio.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
typedef struct Item { int v; } Item;
typedef struct List { char *buf; size_t cap; Item *first; const char *title; } List;
static char scratch[16] = "abc";
int  list_put(List *l, const char *s, size_t n){ char *q = malloc(l->cap*2); memcpy(q,l->buf,l->cap); free(l->buf); l->buf=q; l->cap*=2; (void)s;(void)n; return 0; }
void list_clear(List *l){ free(l->first); l->first=0; }
void list_free(List *l){ free(l->buf); free(l->first); free(l); }
int  list_count(const List *l){ return (int)l->cap; }
void list_title(List *l, const char *s, size_t n){ (void)n; l->title = s; }
int  log_it(int x){ snprintf(scratch,sizeof scratch,"%d",x); return 0; }
/* the Pank bodies */
static int a(List*l,const uint8_t*t,size_t n){ list_put(l,(const char*)t,n); return n? t[0]:0; }   /* t inside l->buf */
static int b(List*l,const Item*i){ list_clear(l); return i->v; }                                     /* i inside l */
static int c(List*l){ list_free(l); return list_count(l); }                                          /* released through ref */
static int d(const uint8_t*t,size_t n){ int before=t[0]; (void)n; log_it(7); return before==t[0]; }  /* t is C's own global */
int main(int argc,char**argv){ (void)argc; List*l=calloc(1,sizeof*l); l->buf=strdup("hello"); l->cap=6; l->first=calloc(1,sizeof(Item));
 int r=-1; switch(argv[1][0]){case 'a':r=a(l,(uint8_t*)l->buf,5);break;case 'b':r=b(l,l->first);break;case 'c':r=c(l);break;case 'd':r=d((uint8_t*)scratch,3);break;}
 printf("r=%d\n",r); return 0; }
