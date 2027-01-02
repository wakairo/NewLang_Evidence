#!/usr/bin/env python3
"""samerun.py OLD NEW LIST.json -- programs (group, name, path) whose C text differs between two compilers: do both do the same when they run? Only programs with main and no extern.
1 the machine code of gcc -O2, with names and labels taken out, is the same (then nothing is left to see); 2 both run with a trace that does not know the names in the C: the operands of every comparison and every index (gcc -O0
-fsanitize-coverage=trace-cmp), every malloc with its size, every free, the exit status; once without a failure and once for each of the first three allocations failing. 3 the new one runs clean under ASan and UBSan. 4 where the comparisons are not the same: every number that a variable of the source gets in the old C it gets in the new C, in that order (addresses, and constants written in the C, left out; the names nl_local_N are the same in both)."""
import collections,json,os,re,subprocess,sys,tempfile
from concurrent.futures import ProcessPoolExecutor
RT=r'''#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
static long n; static int at=-1,k; static void e(void){fflush(stderr);} 
static uint64_t a_(uint64_t x){return x>>44&&!(x>>47)?12345678:x;} /* an address */
#define T(b) void __sanitizer_cov_trace_cmp##b(uint64_t x,uint64_t y){if(n++<200000)fprintf(stderr,"c %llu %llu\n",(unsigned long long)a_(b<8?x&((1ull<<(8*(b%8)))-1):x),(unsigned long long)a_(b<8?y&((1ull<<(8*(b%8)))-1):y));} void __sanitizer_cov_trace_const_cmp##b(uint64_t x,uint64_t y){__sanitizer_cov_trace_cmp##b(x,y);}
T(1) T(2) T(4) T(8)
void __sanitizer_cov_trace_switch(uint64_t v,void*p){fprintf(stderr,"s %llu\n",(unsigned long long)v);}
void *__real_malloc(size_t); void __real_free(void*); void *__real_calloc(size_t,size_t); void *__real_aligned_alloc(size_t,size_t);
static int no(void){ if(at<-0&&at==-1){char*s=getenv("FAIL_AT"); at=s?atoi(s):0;} return ++k==at; }
void *__wrap_malloc(size_t s){fprintf(stderr,"m %zu\n",s);return no()?0:__real_malloc(s);} void *__wrap_calloc(size_t a,size_t b){fprintf(stderr,"z %zu\n",a*b);return no()?0:__real_calloc(a,b);}
void *__wrap_aligned_alloc(size_t a,size_t b){fprintf(stderr,"m %zu\n",b);return no()?0:__real_aligned_alloc(a,b);} void __wrap_free(void*p){fprintf(stderr,"f %d\n",p!=0);__real_free(p);}
'''
VAL='#include <stdio.h>\n#include <stdint.h>\nstatic void nv_(const void*p,size_t s,int k){uint64_t v=0; if(!k)return; __builtin_memcpy(&v,p,s); if(v<(1ull<<44))printf("%llu\\n",(unsigned long long)v);}\n#define NV_(x) nv_(&(x),sizeof(x),_Generic((x),uint8_t:1,uint16_t:1,uint32_t:1,size_t:1,_Bool:1,default:0));\n'
LIT=re.compile(r'= \(*(?:\(?\w+\))?\(?(?:UINTMAX_C\()?\d+[uUlL]*\)*;$')
def told(t,old=0): return VAL+re.sub(r'^( +(?:const )?(?:(?:uint\d+_t|size_t|_Bool|uintptr_t) (?:const )?)?([A-Za-z_]\w*) = [^;\n]*;)$',lambda m:m[1] if not m[2].startswith('nl_local_') or old and LIT.search(m[1]) else f'{m[1]} NV_({m[2]})',t,flags=re.M)
W='-Wl,--wrap=malloc,--wrap=calloc,--wrap=free,--wrap=aligned_alloc'
def asm(t): # names and labels out, in the order they come
    d={}; t=re.sub(r'^\s*\.(file|ident|loc|size|type|globl|local|section|p2align|align).*\n','',t,flags=re.M); return re.sub(r'\.L\w+|nl_\w+',lambda m:d.setdefault(m[0],f'@{len(d)}'),t)
def sh(c,d,**e): return subprocess.run(c,shell=True,cwd=d,capture_output=True,text=True,timeout=300,env={**os.environ,**e})
def one(j):
    g,n,p=j
    with tempfile.TemporaryDirectory(dir='/dev/shm') as d:
        open(d+'/rt.c','w').write(RT); A=[]
        for v,c in zip('ab',(O,N)):
            if subprocess.run([c,'--emit-c17-to',f'{d}/{v}.c',p],capture_output=True).returncode: return n,'NO C '+v,0
            q=sh(f'gcc -std=c17 -O2 -w -S {v}.c -o {v}.s && gcc -std=c17 -O0 -w -fsanitize-coverage=trace-cmp -c {v}.c -o {v}.o && gcc -O0 -w -c rt.c -o rt.o && gcc {v}.o rt.o {W} -o {v}',d)
            if q.returncode: return n,'NO BUILD '+q.stderr[:200],0
            A.append(asm(open(f'{d}/{v}.s').read()))
        T=[[(q:=sh('timeout 4 ./'+v,d,FAIL_AT=str(f))) and (q.returncode,q.stderr) for f in range(4)] for v in 'ab']; q=sh('gcc -std=c17 -g -w -fsanitize=address,undefined -fno-sanitize-recover=all b.c -o s && timeout 10 ./s',d)
        lines=T[0][0][1].count('\n'); same=T[0]==T[1]
        if not same:  # one may compare more often: is the shorter trace in the longer one, in order; allocations and status always the same
            f=lambda t:[l for l in t.split('\n') if l[:1] in'mzf']; sub=lambda a,b:(lambda i:all(x in i for x in a))(iter(b))
            same='allocations and status the same, one trace within the other' if all(x[0]==y[0] and f(x[1])==f(y[1]) and (sub(x[1].split('\n'),y[1].split('\n')) or sub(y[1].split('\n'),x[1].split('\n'))) for x,y in zip(*T)) else 'allocations and status the same, comparisons DIFFER' if all(x[0]==y[0] and f(x[1])==f(y[1]) for x,y in zip(*T)) else 'DIFFERENT'
        vals=''
        if same is not True and 'DIFFERENT' not in same:
            o=[]
            for v in 'ab':
                open(f'{d}/{v}v.c','w').write(told(open(f'{d}/{v}.c').read(),v=='a')); q2=sh(f'gcc -std=gnu17 -O0 -w {v}v.c -o {v}v && timeout 4 ./{v}v | head -3000',d); o.append(q2.stdout.split() if not q2.stderr else ['?'+q2.stderr[:80]])
            o[0]=o[0][:1000]; i=iter(o[1]); vals=' | no values: '+o[0][0][:60]+o[1][0][:60] if o[0][:1] and o[0][0][0]=='?' or o[1][:1] and o[1][0][0]=='?' else ' | the old C names no number' if not o[0] else ' | numbers of the old C all in the new, in order' if all(x in i for x in o[0]) else ' | numbers, each found but another order' if not collections.Counter(o[0])-collections.Counter(o[1]) else ' | NUMBERS DIFFER'
        return n,('machine code same' if A[0]==A[1] else 'machine code other')+' | '+('trace same'+(' (does not end; the first 20,000 comparisons)' if T[0][0][0]==124 else '') if same is True else same)+' | '+('clean' if q.returncode==T[1][0][0] and 'rror' not in q.stderr else 'NOT CLEAN '+q.stderr[:100])+vals,lines
if __name__=='__main__':
    O,N=map(os.path.abspath,sys.argv[1:3]); L=json.load(open(sys.argv[3])); 
    if len(sys.argv)>4: L=L[::int(sys.argv[4])]
    R=list(ProcessPoolExecutor(4).map(one,L,chunksize=4)); C=collections.Counter(r[1] for r in R)
    for k,v in C.most_common(): print(v,k,[r[0] for r in R if r[1]==k][:3])
    print('programs',len(R),'trace with something in it',sum(r[2]>0 for r in R),'median lines',sorted(r[2] for r in R)[len(R)//2])
