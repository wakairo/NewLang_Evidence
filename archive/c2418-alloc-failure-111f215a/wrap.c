#include <stdio.h>
#include <stdlib.h>
#include <signal.h>
#include <unistd.h>
void *__real_malloc(size_t); void __real_free(void*);
static struct {void*p; int live;} t[256]; static int n, bad; static unsigned mask; static int init;
static void rep(void){ int l=0; for(int i=0;i<n;i++) l+=t[i].live; fprintf(stderr," | tries=%d leak=%d bad=%d\n",n,l,bad);}
static void ab(int s){(void)s; rep(); _exit(134);}
static void in(void){ if(!init){init=1; const char*e=getenv("MASK"); mask=e?(unsigned)atoi(e):0; atexit(rep); signal(SIGABRT,ab);} }
void *__wrap_malloc(size_t s){ in(); int i=n++; if(mask>>i&1u){t[i].p=0; fprintf(stderr,"F%d ",i); return 0;} t[i].p=__real_malloc(s); t[i].live=1; fprintf(stderr,"A%d ",i); return t[i].p;}
void __wrap_free(void*p){ in(); if(!p)return; for(int i=n-1;i>=0;i--) if(t[i].p==p&&t[i].live){t[i].live=0; fprintf(stderr,"D%d ",i); __real_free(p); return;} bad++; fprintf(stderr,"BAD ");}
