import sys,subprocess,re,os
sys.path[:0]=['/tmp/w/tmix','/home/user/NewLang_Evidence/f2606','/home/user/NewLang_Evidence/f2619']
import heavy,chainfuzz
M,C='/tmp/c/m5-b/newlangc','/tmp/c/c2-b/newlangc'
def ck(k,t):
    open('/tmp/w/dbgd/t.nl','w').write(t); q=subprocess.run([k,'--check','/tmp/w/dbgd/t.nl'],capture_output=True,text=True); return q.returncode,q.stderr.split('error')[-1][:100].strip()
D='/tmp/w/dbgd/lib'
HD="""#include "x.h"
#include <stdio.h>
#include <stdlib.h>
#include <sys/mman.h>
int main(){ unsigned long n=0; srand(7); uint64_t big[]={0,1,2,3,UINT64_MAX,UINT64_MAX-1,1ull<<32,1ull<<63};
char*pg=mmap(0,8192,PROT_READ|PROT_WRITE,MAP_PRIVATE|MAP_ANONYMOUS,-1,0); mprotect(pg+4096,4096,PROT_NONE);
for(int it=0;it<200000;it++){ """
SP=HD+"""size_t len=rand()%30; unsigned char*s=(unsigned char*)pg+4096-len; for(size_t i=0;i<len;i++) s[i]=rand()%3?rand()%4:(rand()%2?10:rand()); size_t a=rand()%3?rand()%32:big[rand()%8]; n^=FN(s,len,a);} printf("%lu\\n",n);}"""
GO=HD+"""size_t a=rand()%2?rand()%130:big[rand()%8], b=rand()%2?rand()%130:big[rand()%8]; n^=go(a,b);} printf("%lu\\n",n);}"""
L=[(x,heavy.prog(x)) for x in (4187700668,4187701855)]+[(x,chainfuzz.gen(x)) for x in range(7735000,7735800)]
for s,t in L:
    if s<8000000 and (ck(M,t)[0]==0 or ck(C,t)[0]): continue
    a,b=ck(M,t),ck(C,t); H=re.findall(r'fn (h\d+)\(s',t); last=max(H) if H else 'go'
    r=''
    if b[0]==0:
        u=t.replace(f'fn {last}(s: span<write,u8>',f'export(c) fn {last}(nonnull s: span<write,u8>').replace('fn main() -> unit { unit }','')
        subprocess.run(['rm','-rf',D]); os.makedirs(D); open('/tmp/w/dbgd/u.nl','w').write(u); q=subprocess.run([C,'--emit-c-library',D+'/x','/tmp/w/dbgd/u.nl'],capture_output=True,text=True); r=(q.returncode,q.stderr[:200],os.listdir(D) if os.path.isdir(D) else os.listdir('/tmp/w/dbgd'))
        open(D+'/d.c','w').write((SP.replace('FN',last) if H else GO)); z=subprocess.run(['clang-18','-O1','-Wno-everything','-fsanitize=unsigned-integer-overflow,integer-divide-by-zero','-fsanitize-trap=all','x.c','d.c','-o','d'],cwd=D,capture_output=True,text=True); r=z.stderr[:200] or (lambda e:(e.returncode,e.stdout.strip(),e.stderr[-300:]))(subprocess.run([D+'/d'],capture_output=True,text=True))
    print(s,a[0],b[0],r)
