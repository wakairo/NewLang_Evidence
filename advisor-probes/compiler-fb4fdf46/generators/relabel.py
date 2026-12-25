import re,subprocess
P='/tmp/w/probes/advisor-probes/'
L=[('compiler-077e340f/idioms/compact_inplace_BAD','w1'),('compiler-077e340f/idioms/maxidx_BAD','r'),('compiler-077e340f/idioms/maxidx_inv_BAD','r'),('compiler-077e340f/idioms/reverse_BAD','w'),('compiler-077e340f/loops/keep_const_BAD','r'),('compiler-077e340f/loops/keep_len_BAD','r'),('compiler-077e340f/loops/keep_param_BAD','rn'),('compiler-4be6b586/heap/inssort_heap_BAD0','w'),('compiler-077e340f/loops/keep_arr_BAD','arr5'),('compiler-5c5ecc33/range/loop_count_BAD','arr8')]
for i,(f,k) in enumerate(L):
    s=open(P+f+'.nl').read(); s=s[:s.index('fn main')]
    j=s.rindex('fn f('); 
    s=s[:j]+'export(c) '+re.sub(r'\bfn f\((\w)',r'fn f(nonnull \1',s[j:],1)
    n=f't{i}'; open(n+'.nl','w').write(s)
    r=subprocess.run(['/tmp/w/b_new/newlangc','--emit-c-library',n,n+'.nl'],capture_output=True,text=True)
    if r.returncode: print(f,'LIB',r.stderr[:200]); continue
    call={'w1':'f(b,n,1)','r':'f(b,n)','w':'f(b,n)','rn':'for(size_t q=0;q<8;q++) f(b,n,q)','arr5':'if(n==5) f(b)','arr8':'if(n==8) f(b,0,3)'}[k]
    open(n+'_m.c','w').write(f'''#include "{n}.h"
#include <stdlib.h>
int main(void){{ long c=0; for(size_t n=0;n<9;n++){{ long m=1; for(size_t i=0;i<n;i++) m*=4; for(long v=0;v<m;v++){{ uint8_t*b=malloc(n?n:1); if(n==0){{free(b); b=malloc(1);}} long t=v; for(size_t i=0;i<n;i++){{b[i]=t%4+(t%4==3?0:0); t/=4;}} uint8_t*o=b; {call}; free(o); c++; }} }} return c==87381?0:3; }}''')
    x=subprocess.run(['gcc-14','-std=c17','-w','-O1','-fsanitize=address,undefined','-fno-sanitize-recover',n+'.c',n+'_m.c','-o',n],capture_output=True,text=True)
    if x.returncode: print(f,'GCC',x.stderr[:300]); continue
    print(f,subprocess.run(['./'+n],capture_output=True,env={'ASAN_OPTIONS':'detect_leaks=0'}).returncode)
