/* HAND-WRITTEN C (not compiler output): what an expired link means in the two carriers. */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
struct lp { unsigned tag; void *ptr; };
struct lu { unsigned tag; uintptr_t ptr; };
__attribute__((noinline)) static void cptr(void){
  void *a=malloc(40); if(!a) exit(2); struct lp stale={1u,a}; free(a);
  void *b=malloc(40); if(!b) exit(2); struct lp fresh={1u,b};
  int eq = stale.ptr==fresh.ptr; int bits = !memcmp(&stale.ptr,&fresh.ptr,sizeof(void*));
  printf("cptr  ==%d bits-equal %d%s\n",eq,bits,eq!=bits?"  <-- disagree":""); free(b); }
__attribute__((noinline)) static void uptr(void){
  void *a=malloc(40); if(!a) exit(2); struct lu stale={1u,(uintptr_t)a}; free(a);
  void *b=malloc(40); if(!b) exit(2); struct lu fresh={1u,(uintptr_t)b};
  int eq = stale.ptr==fresh.ptr; int bits = !memcmp(&stale.ptr,&fresh.ptr,sizeof(uintptr_t));
  printf("uintptr ==%d bits-equal %d%s\n",eq,bits,eq!=bits?"  <-- disagree":""); free(b); }
/* address reuse: the live carrier must still reach the new object */
__attribute__((noinline)) static void reuse(void){
  int *a=malloc(sizeof *a); if(!a) exit(2); *a=1; uintptr_t old=(uintptr_t)a; free(a);
  int *b=malloc(sizeof *b); if(!b) exit(2); *b=2; uintptr_t live=(uintptr_t)b;
  if(old==live) *(int*)(void*)live=3;   /* only the live one is dereferenced */
  printf("reuse same=%d value=%d\n",old==live,*b); free(b); }
int main(void){ cptr(); uptr(); reuse(); return 0; }
