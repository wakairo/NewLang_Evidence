#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>
void*__real_calloc(size_t,size_t);void*__real_malloc(size_t);void*__real_realloc(void*,size_t);void*__real_aligned_alloc(size_t,size_t);void __real_free(void*);
static void*live[4096];static int n,nl;static int bad,cnt;
static int fail(void){static int k=-2;if(k==-2){char*e=getenv("FAILAT");k=e?atoi(e):-1;}return ++n==k;}
static void*add(void*p){cnt++;if(p)live[nl++]=p;return p;}
void*__wrap_calloc(size_t a,size_t b){return fail()?add(0):add(__real_calloc(a,b));}
void*__wrap_malloc(size_t a){return fail()?add(0):add(__real_malloc(a));}
void*__wrap_aligned_alloc(size_t a,size_t b){return fail()?add(0):add(__real_aligned_alloc(a,b));}
void*__wrap_realloc(void*p,size_t a){(void)p;(void)a;bad++;return 0;}
void __wrap_free(void*p){if(!p)return;for(int i=0;i<nl;i++)if(live[i]==p){live[i]=live[--nl];__real_free(p);return;}bad++;}
__attribute__((destructor))static void rep(void){char*f=getenv("REP");if(f){FILE*o=fopen(f,"w");fprintf(o,"%d %d %d\n",cnt,nl,bad);fclose(o);}}
