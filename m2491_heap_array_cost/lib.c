#include <stdlib.h>
#include <string.h>
#include <stdint.h>
typedef unsigned char u8;
__attribute__((noinline)) void sink(u8*p,size_t n){__asm__ volatile(""::"r"(p),"r"(n):"memory");}
__attribute__((noinline)) void c_dup(const u8*s,size_t n){u8*p=malloc(n);if(!p)abort();memcpy(p,s,n);sink(p,n);free(p);}
__attribute__((noinline)) void fill_dup(const u8*s,size_t n){u8*p=malloc(n);if(!p)abort();memset(p,0,n);sink(p,n);memcpy(p,s,n);sink(p,n);free(p);}
__attribute__((noinline)) void calloc_dup(const u8*s,size_t n){u8*p=calloc(n,1);if(!p)abort();sink(p,n);memcpy(p,s,n);sink(p,n);free(p);}
/* append in chunks, doubling */
__attribute__((noinline)) void grow_realloc(const u8*s,size_t tot,size_t ch){size_t cap=64,l=0;u8*p=malloc(cap);while(l+ch<=tot){if(l+ch>cap){while(cap<l+ch)cap*=2;p=realloc(p,cap);if(!p)abort();}memcpy(p+l,s,ch);sink(p,l);l+=ch;}free(p);}
__attribute__((noinline)) void grow_copy(const u8*s,size_t tot,size_t ch,int z){size_t cap=64,l=0;u8*p=malloc(cap);memset(p,0,cap);while(l+ch<=tot){if(l+ch>cap){while(cap<l+ch)cap*=2;u8*q=z?calloc(cap,1):malloc(cap);if(!q)abort();if(!z)memset(q,0,cap);sink(q,cap);memcpy(q,p,l);free(p);p=q;}memcpy(p+l,s,ch);sink(p,l);l+=ch;}free(p);}
/* HeapPrefix: capacity + count, no fill */
typedef struct{u8*p;size_t cap,n;}P;
__attribute__((noinline)) int append(P*w,const u8*s,size_t k){if(k>w->cap-w->n)return 0;memcpy(w->p+w->n,s,k);w->n+=k;return 1;}
static inline int push(P*w,u8 v){if(w->n<w->cap){w->p[w->n++]=v;return 1;}return 0;}
__attribute__((noinline)) void pre_dup(const u8*s,size_t n){P w={malloc(n),n,0};if(!w.p)abort();append(&w,s,n);memset(w.p+w.n,0,w.cap-w.n);sink(w.p,n);free(w.p);}
__attribute__((noinline)) void grow_pre(const u8*s,size_t tot,size_t ch){P w={malloc(64),64,0};while(w.n+ch<=tot){if(ch>w.cap-w.n){size_t c=w.cap;while(c<w.n+ch)c*=2;P q={malloc(c),c,0};if(!q.p)abort();append(&q,w.p,w.n);free(w.p);w=q;}append(&w,s,ch);sink(w.p,w.n);}free(w.p);}
/* element-wise producer */
__attribute__((noinline)) void c_map(const u8*s,size_t n){u8*p=malloc(n);for(size_t i=0;i<n;i++)p[i]=s[i]^0x5a;sink(p,n);free(p);}
__attribute__((noinline)) void fill_map(const u8*s,size_t n){u8*p=malloc(n);memset(p,0,n);sink(p,n);for(size_t i=0;i<n;i++)p[i]=s[i]^0x5a;sink(p,n);free(p);}
__attribute__((noinline)) void push_map(const u8*s,size_t n){P w={malloc(n),n,0};for(size_t i=0;i<n;i++)if(!push(&w,s[i]^0x5a))break;sink(w.p,n);free(w.p);}
/* big capacity, little used */
__attribute__((noinline)) void c_big(const u8*s,size_t n){u8*p=malloc(n);memcpy(p,s,1024);sink(p,1024);free(p);}
__attribute__((noinline)) void fill_big(const u8*s,size_t n){u8*p=malloc(n);memset(p,0,n);sink(p,n);memcpy(p,s,1024);sink(p,1024);free(p);}
__attribute__((noinline)) void calloc_big(const u8*s,size_t n){u8*p=calloc(n,1);sink(p,n);memcpy(p,s,1024);sink(p,1024);free(p);}
