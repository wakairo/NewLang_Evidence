#define _GNU_SOURCE
#include <pthread.h>
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/mman.h>
#include <unistd.h>
#include "big.h"
enum { V=65536, G=4096 };
static unsigned char *m; static char alt[32768];
static size_t hurt(void){ size_t n=0; for(size_t i=0;i<V;i++) n+=m[i]!=0x11; return n; }
static void on(int s,siginfo_t*i,void*u){ (void)s;(void)u; char b[99]; long at=(unsigned char*)i->si_addr-(m+V);
  int k=snprintf(b,99,"SEGV at guard%+ld, bytes already changed beyond the guard: %zu\n",at,hurt()); write(1,b,k); _exit(3); }
static void *run(void *p){ stack_t a={.ss_sp=alt,.ss_size=sizeof alt}; sigaltstack(&a,0);
  struct sigaction s={.sa_sigaction=on,.sa_flags=SA_SIGINFO|SA_ONSTACK}; sigaction(SIGSEGV,&s,0);
  volatile uint64_t r=big(0x5a5a5a5a5a5a5a5a,3); (void)r; return p; }
int main(int c,char**v){ (void)c; size_t S=strtoul(v[1],0,10);
  m=mmap(0,V+G+S,PROT_READ|PROT_WRITE,MAP_PRIVATE|MAP_ANONYMOUS,-1,0);
  memset(m,0x11,V); mprotect(m+V,G,PROT_NONE);
  pthread_attr_t a; pthread_attr_init(&a); if(pthread_attr_setstack(&a,m+V+G,S)) return 9;
  pthread_t t; if(pthread_create(&t,&a,run,0)) return 8; pthread_join(t,0);
  printf("returned, bytes changed beyond the guard: %zu\n",hurt()); }
