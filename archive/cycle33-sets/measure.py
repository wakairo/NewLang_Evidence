"""measure.py COMPILER SET OUT.tsv [PART,PART] [--jobs N]: every program of rewrite.py through the entries --check, --emit-c-library, and --emit-c17-to (there `go` is an
ordinary function that `main` calls with a condition that an allocation decides). What becomes C is built with ASan and
UBSan and run for c = false, true, n = 0..7, 50, 99 (the ladder: 16 numbers) and with every allocation failing in turn: the value, the number of allocations, none left.
OUT.tsv: folder, name, exit and first code and line of --check, the same of the C, seconds and MB of --check, what the run said, exit and
first code of the program with `main`, what its run said (one run, ASan and UBSan).
measure.py --report OUT.tsv [BASE.tsv]: the lines of #2665: bad ones accepted, entries that differ, rewrites that change the answer, by kind of owner; the ladder."""
import sys,os,re,subprocess,tempfile,pathlib,time,collections,resource
from concurrent.futures import ThreadPoolExecutor
import rewrite as W
H='''#include <stdio.h>
#include <stdlib.h>
#include <stdbool.h>
#include "l.h"
static long count,frees,bad,fail;
void *__real_malloc(size_t); void *__real_calloc(size_t,size_t); void *__real_aligned_alloc(size_t,size_t); void __real_free(void*);
#define G if(++count==fail){count_fail++;return NULL;}
static long count_fail;
void *__wrap_malloc(size_t n){G return __real_malloc(n);} void *__wrap_calloc(size_t n,size_t m){G return __real_calloc(n,m);}
void *__wrap_aligned_alloc(size_t a,size_t n){G return __real_aligned_alloc(a,n);} void __wrap_free(void*p){if(p)frees++;__real_free(p);}
static int t(bool c,size_t n,long f,size_t v,long a){count=frees=count_fail=0;fail=f;size_t r=go(c,n);if(r!=v||count!=a||count-count_fail!=frees){printf("c %d n %zu fail %ld: %zu not %zu, %ld allocations not %ld, %ld freed\\n",c,n,f,r,v,count,a,frees);return 1;}return 0;}
int main(void){int b=0;
'''
def lim(): resource.setrlimit(resource.RLIMIT_AS,(6<<30,6<<30)); resource.setrlimit(resource.RLIMIT_CPU,(120,120))
def call(c,a,d):
    with open(d/'err','wb') as e: t=time.time(); p=subprocess.Popen([c,*a],cwd=d,stdout=e,stderr=e,preexec_fn=lim); _,s,u=os.wait4(p.pid,0); p.returncode=0
    m=re.search(r':(\d+):[\d:-]+: error\(\w+\)\[([A-Z0-9-]+)\]',(d/'err').read_text(errors='replace')) or [0,'0','-']
    return os.waitstatus_to_exitcode(s),m[2],m[1],u.ru_utime+u.ru_stime,u.ru_maxrss/1024
def native(d,run,ladder):
    R=[]
    for n in (range(16) if ladder else (*range(8),50,99)):
        for c in((1,) if ladder else (0,1)):
            f=0
            while True:
                v,a=run(c,n,f); R.append(f'b|=t({c},{n}u,{f},{v}u,{a});')
                f+=1
                if f>a: break
    (d/'m.c').write_text(H+'\n'.join(R)+'\nreturn b;}\n')
    g=subprocess.run(['gcc','-std=c17','-O1','-g0','-fsanitize=address,undefined','-fno-sanitize-recover=all','-I.','l.c','m.c','-o','x',*('-Wl,--wrap='+x for x in('malloc','calloc','aligned_alloc','free'))],cwd=d,capture_output=True,text=True)
    if g.returncode: return 'BUILD '+g.stderr.replace('\n',' ')[:200]
    try: x=subprocess.run(['./x'],cwd=d,capture_output=True,text=True,timeout=60)
    except subprocess.TimeoutExpired: return 'TIMEOUT'
    return 'right' if x.returncode==0 else 'WRONG '+(x.stdout+x.stderr).replace('\n',' ').replace('\t',' ')[:300]
MAIN='''fn main() -> unit {
    let t = match open(u8(2)) { Empty => { false }, Full(z) => { let v = end(z); true }, };
    let r = go(t, usize(6)); let q = go(t, usize(1)); assert(r < usize(1000)); assert(q < usize(1000))
}
'''
def program(c,t,d,good):
    (d/'p.nl').write_text(t.replace('export(c) fn go','fn go')+MAIN); e=call(c,['--emit-c17-to','p.c','p.nl'],d)
    if e[0] or not good: return e[0],e[1],'-' if e[0] else 'ACCEPTED'
    g=subprocess.run(['gcc','-std=c17','-O1','-g0','-fsanitize=address,undefined','-fno-sanitize-recover=all','p.c','-o','p'],cwd=d,capture_output=True,text=True)
    return e[0],e[1],'BUILD' if g.returncode else 'right' if subprocess.run(['./p'],cwd=d,capture_output=True,timeout=60).returncode==0 else 'WRONG'
def one(j):
    c,S,(d0,name,kind,base,rw)=j
    with tempfile.TemporaryDirectory() as d:
        d=pathlib.Path(d); t=(S/d0/(name+'.nl')).read_text(); (d/'a.nl').write_text(t); k=call(c,['--check','a.nl'],d); e=call(c,['--emit-c-library','l','a.nl'],d); r='-'
        if e[0]==0:
            if d0=='bad': r='ACCEPTED'
            else: text,run=W.ladder(kind,int(rw),base) if d0=='ladder' else W.build(kind,base,() if rw=='-' else rw.split()); assert text==t; r=native(d,run,d0=='ladder')
        m=program(c,t,d,d0!='bad')
    return d0,name,*k[:3],*e[:3],f'{k[3]:.2f}',f'{k[4]:.0f}',r,*m
def measure(c,S,out,parts=None,jobs=4):
    S=pathlib.Path(S); L=[l.split('\t')[:5] for l in open(S/'LIST.tsv')]; J=[(os.path.abspath(c),S,l) for l in L if not parts or l[0] in parts.split(',')]
    with ThreadPoolExecutor(int(jobs)) as x,open(out,'w') as o:
        for r in x.map(one,J): print(*r,sep='\t',file=o)
def report(f,base=None):
    T={tuple(l.split('\t')[:2]):l.rstrip('\n').split('\t') for l in open(f)}; B={tuple(l.split('\t')[:2]):l.rstrip('\n').split('\t') for l in open(base)} if base else {}
    both=lambda r:r[2]==r[5]==r[11]=='0'; C=collections.Counter
    bad=[k for k,r in T.items() if k[0]=='bad' and '0' in(r[2],r[5],r[11])]; print('bad ones:',sum(k[0]=='bad' for k in T),'accepted by an entry:',len(bad),bad[:5])
    print('bad ones refused with:',C(r[3] for k,r in T.items() if k[0]=='bad').most_common(8))
    print('exits that are not 0 or 3:',[k[1] for k,r in T.items() if not{r[2],r[5],r[11]}<={'0','3'}][:5]); dif=[k[1] for k,r in T.items() if len({r[2],r[5],r[11]})>1]; print('the three entries differ:',len(dif),C(n.split('.')[0] for n in dif),dif[:4])
    w=[(k[1],r[10]) for k,r in T.items() if r[10] not in('-','right','ACCEPTED') or r[13] not in('-','right','ACCEPTED')]; print('C that is wrong:',len(w),w[:3],'| ran right:',sum(r[10]=='right' for r in T.values()))
    print('\n| owner | base | base passes | one rewrite: pass | two: pass | extra: pass |\n| --- | --- | --- | --- | --- | --- |'); M=C(); N=C()
    for kind in('ptr','heap'):
        for b in W.BASES:
            G=[(k[1].split('.')[2:],r) for k,r in T.items() if k[0]=='good' and k[1].split('.')[:2]==[kind,b]]
            if not G: continue
            x=lambda n,e:(sum(both(r) for w,r in G if len(w)==n and bool(W.EXTRA&set(w))==e),sum(len(w)==n and bool(W.EXTRA&set(w))==e for w,r in G)); z=next((both(r) for w,r in G if not w),None)
            e=[x(1,True),x(2,True)]; print(f'| {kind} | {b} | {z} | {x(1,False)[0]}/{x(1,False)[1]} | {x(2,False)[0]}/{x(2,False)[1]} | {e[0][0]+e[1][0]}/{e[0][1]+e[1][1]} |')
            if z: M[kind]+=sum(x(n,False)[1]-x(n,False)[0] for n in(1,2)); M[kind+', extra']+=sum(q[1]-q[0] for q in e)
            for w,r in G:
                if not both(r): N[kind,r[3] if r[2]!='0' else 'C only: '+(r[6] if r[5]!='0' else r[12])]+=1
    print('\nthe answer changes (the base passes, a rewrite does not):',dict(M)); print('refused with:',N.most_common(12))
    for kind in('ptr','heap'):
        for w in W.REW:
            q=[both(r) for k,r in T.items() if k[0]=='good' and k[1].startswith(kind) and k[1].split('.')[2:]==[w]]
            if q: print(f'  {kind} {w} alone: {sum(q)}/{len(q)}',end=';')
        print()
    print('\n| ladder | '+' | '.join(map(str,W.STEPS))+' |\n|'+' --- |'*(len(W.STEPS)+1))
    for kind in('ptr','heap'):
        for s in W.SHAPES:
            r=[T.get(('ladder',f'{kind}.{s}.{n}')) for n in W.STEPS]
            if any(r): print(f'| {kind} {s} | '+' | '.join(f'{"ok" if both(x) else (x[3]+"/"+x[6]+"/"+x[12] if len({x[3],x[6],x[12]})>1 else x[3])} {x[8]} s {x[9]} MB' for x in r if x)+' |')
    if B: lost=[k for k in T if k in B and ((B[k][2]=='0' and T[k][2]!='0') or (B[k][5]=='0' and T[k][5]!='0') or (B[k][11]=='0' and T[k][11]!='0'))]; print('\nlost against the base version:',len(lost),lost[:5])
if __name__=='__main__':
    a=sys.argv[1:]; j=4
    if '--jobs' in a: i=a.index('--jobs'); j=a[i+1]; del a[i:i+2]
    report(*a[1:]) if a[0]=='--report' else measure(*a[:4],jobs=j)
