/* Handwritten C: the "fill from the front" view used for a C function that writes.
   Not output of the Pank compiler.  view = {p, filled, cap}; C gets p+filled, cap-filled. */
#define _GNU_SOURCE
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <wchar.h>
#include <locale.h>
#include <sys/random.h>
struct view { void *p; size_t filled, cap; };
/* result r (as a mathematical integer) counts elements only when 0 <= r <= rest */
static size_t took_s(int64_t r, size_t rest){ return r >= 0 && (uint64_t)r <= rest ? (size_t)r : 0; }
static size_t took_u(uint64_t r, size_t rest){ return r <= rest ? (size_t)r : 0; }
static int bad;
static void show(const char *n, struct view *v, size_t es, long long r){
  /* every element counted as filled must differ from the 0xA5 poison somewhere (sources never contain it) */
  for (size_t i = 0; i < v->filled; ++i){ unsigned char *e=(unsigned char*)v->p+i*es; int w=0; for(size_t k=0;k<es;k++) w|= e[k]!=0xA5; if(!w){bad=1; printf("  UNWRITTEN %zu\n",i);} }
  printf("%-34s result=%lld filled=%zu/%zu\n", n, r, v->filled, v->cap); }
#define NEW(T,n) struct view v={malloc((n)*sizeof(T)),0,(n)}; memset(v.p,0xA5,(n)*sizeof(T))
int main(void){ setlocale(LC_ALL,"C.UTF-8"); int f[2]; assert(!pipe(f)); 
 { NEW(uint8_t,8); assert(write(f[1],"abc",3)==3); int64_t r=read(f[0],(uint8_t*)v.p+v.filled,v.cap-v.filled); v.filled+=took_s(r,v.cap-v.filled); show("read, short",&v,1,r);
   assert(write(f[1],"defghijk",8)==8); r=read(f[0],(uint8_t*)v.p+v.filled,v.cap-v.filled); v.filled+=took_s(r,v.cap-v.filled); show("read again, into the rest",&v,1,r); }
 { NEW(uint8_t,8); int64_t r=read(-1,v.p,v.cap); v.filled+=took_s(r,v.cap); show("read, error",&v,1,r);}
 { NEW(uint8_t,8); FILE*t=tmpfile(); fputs("xy",t); rewind(t); uint64_t r=fread(v.p,1,v.cap,t); v.filled+=took_u(r,v.cap); show("fread, end of file",&v,1,(long long)r);}
 { NEW(int32_t,8); uint64_t r=mbstowcs(v.p,"h\xc3\xa9",v.cap); v.filled+=took_u(r,v.cap); show("mbstowcs",&v,4,(long long)r);}
 { NEW(int32_t,8); uint64_t r=mbstowcs(v.p,"h\xff",v.cap); v.filled+=took_u(r,v.cap); show("mbstowcs, (size_t)-1",&v,4,(long long)r);}
 { NEW(uint8_t,4); int64_t r=snprintf(v.p,v.cap,"%s","longer"); v.filled+=took_s(r,v.cap); show("snprintf, cut (count is wished)",&v,1,r);}
 { NEW(uint8_t,8); int64_t r=getentropy(v.p,v.cap); v.filled+=took_s(r,v.cap); show("getentropy, 0 means all written",&v,1,r);}
 { NEW(uint32_t,8); memset(v.p,0xA5,32); lseek(0,0,0); int g[2]; assert(!pipe(g)); assert(write(g[1],"abcdefgh",8)==8); int64_t r=read(g[0],v.p,v.cap); v.filled+=took_s(r,v.cap); show("read into u32 (BYTES, bad decl)",&v,4,r);}
 printf(bad?"some element counted but not written (expected only for the bad declaration)\n":"ok\n"); return 0; }
