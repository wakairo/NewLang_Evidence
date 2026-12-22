/* fault injection + allocation ledger; linked with --wrap=malloc,free */
#include <stdio.h>
#include <stdlib.h>
void *__real_malloc(size_t); void __real_free(void *);
static long n, fail_at = -1, sticky, live, okc, frees; static void *own[64]; static char order[256]; static int ol;
__attribute__((constructor)) static void init(void){ char *s=getenv("FAIL_AT"); if(s) fail_at=atol(s); sticky = getenv("FAIL_STICKY")!=0; }
void *__wrap_malloc(size_t z){ long i=n++; if(fail_at>=0 && (i==fail_at || (sticky && i>fail_at))) return 0;
 void *p=__real_malloc(z); own[okc++]=p; live++; return p; }
void __wrap_free(void *p){ long i; for(i=okc-1;i>=0;i--) if(own[i]==p) break; if(i<0){ fprintf(stderr,"BADFREE\n"); _Exit(99);} own[i]=0; live--; frees++; ol+=snprintf(order+ol,sizeof order-ol,"%ld ",i); __real_free(p); }
__attribute__((destructor)) static void fini(void){ char *f=getenv("LEDGER"); if(f){ FILE *o=fopen(f,"w"); fprintf(o,"req=%ld ok=%ld live=%ld order=%s\n",n,okc,live,order); fclose(o);} }
