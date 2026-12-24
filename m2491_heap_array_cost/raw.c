#include <stdlib.h>
#include <string.h>
#include <stdint.h>
typedef unsigned char u8; typedef uint32_t u32;
typedef struct{u32*p;size_t cap,n;}P;
#define N __attribute__((noinline))
N void sink(void*p){__asm__ volatile(""::"r"(p):"memory");}
/* every slot written once, scattered order i*K mod n (n a power of two, K odd) */
#define IX(i) (((i)*0x9E3779B1u)&(n-1))
N void c_scatter(const u32*s,size_t n){u32*p=malloc(n*4);if(!p)abort();for(size_t i=0;i<n;i++)p[IX(i)]=s[i];sink(p);free(p);}
N void z_scatter(const u32*s,size_t n){u32*p=malloc(n*4);if(!p)abort();memset(p,0,n*4);sink(p);for(size_t i=0;i<n;i++)p[IX(i)]=s[i];sink(p);free(p);}
/* write_at through a reference to the owner; bound already proved / tested each time */
N void w_fill(P*w,const u32*s,size_t n){for(size_t i=0;i<n;i++)w->p[IX(i)]=s[i];}
N void g_fill(P*w,const u32*s,size_t n){for(size_t i=0;i<n;i++){size_t k=IX(i);if(k<w->cap)w->p[k]=s[i];}}
N int set_filled(P*w,size_t k){if(k<w->n||k>w->cap)return 0;w->n=k;return 1;}
N void u_scatter(const u32*s,size_t n){P w={malloc(n*4),n,0};if(!w.p)abort();w_fill(&w,s,n);if(!set_filled(&w,n))abort();sink(w.p);free(w.p);}
N void ug_scatter(const u32*s,size_t n){P w={malloc(n*4),n,0};if(!w.p)abort();g_fill(&w,s,n);if(!set_filled(&w,n))abort();sink(w.p);free(w.p);}
/* sparse table: n slots, 256 keys, zeroed control bytes, slots left unwritten, then read back */
N u32 c_tab(const u32*s,size_t n){u8*c=calloc(n,1);u32*p=malloc(n*4);u32 r=0;for(size_t i=0;i<256;i++){size_t k=IX(i);c[k]=1;p[k]=s[i];}sink(p);for(size_t i=0;i<256;i++){size_t k=IX(i);if(c[k])r+=p[k];}free(c);free(p);return r;}
N u32 z_tab(const u32*s,size_t n){u8*c=calloc(n,1);u32*p=malloc(n*4);memset(p,0,n*4);sink(p);u32 r=0;for(size_t i=0;i<256;i++){size_t k=IX(i);c[k]=1;p[k]=s[i];}sink(p);for(size_t i=0;i<256;i++){size_t k=IX(i);if(c[k])r+=p[k];}free(c);free(p);return r;}
N void tw(P*w,u8*c,const u32*s,size_t n){for(size_t i=0;i<256;i++){size_t k=IX(i);if(k<w->cap){c[k]=1;w->p[k]=s[i];}}}
N u32 tr(const P*w,const u8*c,size_t n){u32 r=0;for(size_t i=0;i<256;i++){size_t k=IX(i);if(k<w->cap&&c[k])r+=w->p[k];}return r;}
N u32 u_tab(const u32*s,size_t n){u8*c=calloc(n,1);P w={malloc(n*4),n,0};tw(&w,c,s,n);sink(w.p);u32 r=tr(&w,c,n);free(c);free(w.p);return r;}
/* growth: append 64 elements at a time, doubling */
#define CH 64
N int append(P*w,const u32*s,size_t k){if(k>w->cap-w->n)return 0;memcpy(w->p+w->n,s,k*4);w->n+=k;return 1;}
N void c_grow(const u32*s,size_t n){size_t cap=64,l=0;u32*p=malloc(cap*4);while(l+CH<=n){if(l+CH>cap){cap*=2;p=realloc(p,cap*4);if(!p)abort();}memcpy(p+l,s,CH*4);sink(p);l+=CH;}free(p);}
N void copy_grow(const u32*s,size_t n){P w={malloc(256),64,0};while(w.n+CH<=n){if(!append(&w,s,CH)){P q={malloc(w.cap*8),w.cap*2,0};if(!q.p)abort();append(&q,w.p,w.n);free(w.p);w=q;append(&w,s,CH);}sink(w.p);}free(w.p);}
/* same with raw unchecked element writes instead of append: does removing checks help? */
N void raw_grow(const u32*s,size_t n){u32*p=malloc(256);size_t cap=64,l=0;while(l+CH<=n){if(l+CH>cap){u32*q=malloc(cap*8);if(!q)abort();memcpy(q,p,l*4);free(p);p=q;cap*=2;}memcpy(p+l,s,CH*4);sink(p);l+=CH;}free(p);}
N int resize(P*w,size_t c){if(c<w->n||c>PTRDIFF_MAX/4)return 0;u32*q=realloc(w->p,c*4);if(!q)return 0;w->p=q;w->cap=c;return 1;}
N void rs_grow(const u32*s,size_t n){P w={malloc(256),64,0};while(w.n+CH<=n){if(!append(&w,s,CH)){if(!resize(&w,w.cap*2))abort();append(&w,s,CH);}sink(w.p);}free(w.p);}
