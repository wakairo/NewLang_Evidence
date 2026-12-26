/* 生成されたCの t(k) を呼び、値・成功した確保の数・解放の数を出す。argv: k:n ... (n番目の確保を失敗させる。0なら失敗なし) */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <stddef.h>
#include LIB_H
static long allocs, frees, tries, fail_nth; static int on;
void *__real_malloc(size_t); void *__real_calloc(size_t,size_t); void __real_free(void*);
void *__real_aligned_alloc(size_t,size_t); int __real_posix_memalign(void**,size_t,size_t); void *__real_realloc(void*,size_t);
static int deny(void){ return on && ++tries==fail_nth; }
void *__wrap_malloc(size_t n){ if(deny())return 0; void*p=__real_malloc(n); if(on&&p)allocs++; return p; }
void *__wrap_calloc(size_t a,size_t b){ if(deny())return 0; void*p=__real_calloc(a,b); if(on&&p)allocs++; return p; }
void *__wrap_aligned_alloc(size_t a,size_t b){ if(deny())return 0; void*p=__real_aligned_alloc(a,b); if(on&&p)allocs++; return p; }
int __wrap_posix_memalign(void**o,size_t a,size_t b){ if(deny())return 12; int r=__real_posix_memalign(o,a,b); if(on&&!r)allocs++; return r; }
void *__wrap_realloc(void*p,size_t n){ if(on)allocs+=1000; return __real_realloc(p,n); }
void __wrap_free(void*p){ if(on&&p)frees++; __real_free(p); }
int main(int c,char**v){
  for(int i=1;i<c;i++){ char*e; size_t k=strtoull(v[i],&e,10); long n=strtol(e+1,0,10);
    allocs=frees=tries=0; fail_nth=n; on=1; unsigned long long r=(unsigned long long)t(k); on=0;
    printf("%zu %ld %llu %ld %ld\n",k,n,r,allocs,frees); }
  return 0; }
