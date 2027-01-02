"""memruns.py NEWLANGC ASSURANCE.py SEED PROGRAMS EDITS [OUT]: asserts whose value comes through memory, for the assurance record of Track B (#2677, cycle 35). Its own runs.py makes integers only.
A program: functions that read and write a struct and an array through refs and spans, hand a HeapArray in and out, copy from one ref to another, keep a number in C (put, get); asserts in them and in two functions that C may call. An edit: one function is written anew, or one of its constants, fields or statements changes.
The truth is not computed here: both versions are compiled (gcc -O0) with a mark before every assert, and run for all inputs of a small set and for two calls one after the other; the mark tells which assert stopped.
WRONG: the record says `continues` for an assert that never stopped before and stops now. Under assume no old assert may fail, and only the first that fails counts."""
import sys,os,re,random,subprocess,tempfile,collections,importlib.util,copy
from concurrent.futures import ProcessPoolExecutor
N,T=map(os.path.abspath,sys.argv[1:3]); SEED,PR,ED=map(int,sys.argv[3:6]); OUT=sys.argv[6] if len(sys.argv)>6 else None
sys.path.insert(0,os.path.dirname(T)); import assurance as A
SIG={'rd':'(r: ref<read,Cell>, x: u8) -> u8','wr':'(w: ref<write,Cell>, x: u8) -> unit','cp':'(w: ref<write,Cell>, r: ref<read,Cell>) -> unit','sr':'(s: span<read,u8>, x: u8) -> u8','sw':'(s: span<write,u8>, x: u8) -> unit','hp':'(h: HeapArray<u8>, x: u8) -> HeapArray<u8>','vl':'(x: u8) -> u8','vm':'(x: u8) -> u8','go':'(x: u8, y: u8) -> u8','also':'(x: u8, y: u8) -> u8'}
ORDER=['vl','rd','sr','wr','cp','sw','hp','vm','go','also']
TOP='struct Cell { a: u8, b: u8 }\nunchecked extern(c) fn put(n: u8) -> unit;\nunchecked extern(c) fn get() -> u8;\n'
class G:
    def __init__(s,R,f,have): s.R=R; s.f=f; s.have=have; s.n=0
    def c(s): return s.R.choice([2,3,4,5,7,8])
    def new(s): s.n+=1; return f'v{s.n}'
    def val(s,V):    # a u8 expression without memory; small
        R=s.R; p=R.random(); a=R.choice(V) if V else f'u8({R.randrange(9)})'
        if p<.35: return f'{{ {a} % u8({s.c()}) }}'
        if p<.5: return f'u8({R.randrange(9)})'
        if p<.65: return f'{{ {{ {a} % u8({s.c()}) }} + u8({R.randrange(4)}) }}'
        if p<.8 and 'vl' in s.have and s.f!='vl': return f'vl({a})'
        if p<.9: return f'{{ if ({a} < u8({s.c()})) {{ u8({R.randrange(9)}) }} else {{ {a} % u8({s.c()}) }} }}'
        return a
    def check(s,V): return f'assert({s.R.choice(V)} < u8({s.R.choice([4,6,8,9,11,12])}));' if V else None
    def body(s):
        R=s.R; f=s.f; V=[x for x in('x','y') if re.search(rf'\b{x}: u8',SIG[f])]; S=[]; fl=lambda:R.choice('ab'); H=s.have
        def let(e): v=s.new(); S.append(f'let {v} = {e};'); V.append(v)
        def maybe(p=.4):
            if R.random()<p and V: S.append(s.check(V[-2:]))
        idx=lambda:f'usize({R.randrange(4)})' if R.random()<.6 or not V else atx(f'{{ usize({R.choice(V)}) % usize(4) }}')
        def atx(e): v='n'+s.new(); S.append(f'let {v} = {e};'); return v
        get=lambda n,i:f'{{ if ({i} < len({n})) {{ read(element({n}, {i})) }} else {{ u8({R.randrange(5)}) }} }}'
        for _ in range(R.choice([1,2,2,3])):
            p=R.random()
            if f in('vl','vm'):
                if p<.2 and R.c_used: let('get()')
                elif p<.35 and R.c_used: S.append(f'put({s.val(V)});')
                elif p<.6 and f=='vm': cell(s,S,V,let,fl)
                elif p<.8 and f=='vm': arr(s,S,V,let,idx,get)
                else: let(s.val(V))
            elif f=='rd':
                if p<.75: let(f'read(r@{fl()})')
                else: let(s.val(V))
            elif f in('wr','cp'):
                if p<.3: let(f'read(w@{fl()})')
                elif p<.5 and 'rd' in H and f=='cp': let(f'rd(r, {s.val(V)})')
                elif p<.6 and f=='cp': let(f'read(r@{fl()})')
                elif p<.7 and 'wr' in H and f=='cp': S.append(f'wr(w, {s.val(V)});')
                else: S.append(f'store(w@{fl()}, {s.val(V)});')
            elif f in('sr','sw'):
                if p<.55: let(get('s',idx()))
                elif f=='sw': i=idx(); S.append(f'if ({i} < len(s)) {{ store(element(s, {i}), {s.val(V)}) }} else {{ unit }};')
                else: let(s.val(V))
            elif f=='hp':
                if p<.4: let(f'loan_read(h) {{ |q| let s = array_span(q); {get("s",idx())} }}')
                elif p<.7 and 'sw' in H: S.append(f'loan_write(h) {{ |q| sw(array_span(q), {s.val(V)}) }};')
                elif 'sr' in H: let(f'loan_read(h) {{ |q| sr(array_span(q), {s.val(V)}) }}')
            else:
                if p<.35: cell(s,S,V,let,fl)
                elif p<.6: arr(s,S,V,let,idx,get)
                elif p<.8: heap(s,S,V,let,idx,get)
                elif p<.9 and 'vm' in H: let(f'vm({s.val(V)})')
                else: let('get()' if R.c_used and R.random()<.5 else s.val(V))
            maybe()
        if f=='wr' or f=='sw' or f=='cp':
            if f=='cp' or R.random()<.7: S.append({'wr':f'store(w@{fl()}, {s.val(V)});','cp':f'store(w@{fl()}, read(r@{fl()}));','sw':f'if (usize(1) < len(s)) {{ store(element(s, usize(1)), {s.val(V)}) }} else {{ unit }};'}[f])
            return S+['unit']
        return S+(['h'] if f=='hp' else [s.val(V[-2:])])
def far(s,S,V):   # an assert on what was just read back from memory
    if s.R.random()<.8: S.append(s.check(V[-1:]))
def cell(s,S,V,let,fl):
    R=s.R; H=s.have; c=f'c{s.new()}'; S.append(f'let {c} = Cell {{ a: {s.val(V)}, b: {s.val(V)} }};')
    for _ in range(R.choice([1,2,3])):
        p=R.random()
        if p<.35 and 'wr' in H: S.append(f'loan_write({c}) {{ |w| wr(w, {s.val(V)}) }};')
        elif p<.55 and 'cp' in H: d=f'd{s.new()}'; S.append(f'let {d} = Cell {{ a: {s.val(V)}, b: {s.val(V)} }}; loan_write({c}) {{ |w| loan_read({d}) {{ |r| cp(w, r) }} }};')
        elif p<.8 and 'rd' in H: let(f'loan_read({c}) {{ |r| rd(r, {s.val(V)}) }}')
        else: S.append(f'loan_write({c}) {{ |w| store(w@{fl()}, {s.val(V)}) }};')
    let(f'loan_read({c}) {{ |r| read(r@{fl()}) }}'); far(s,S,V)
def steps(s,S,V,let,h):
    R=s.R; H=s.have
    for _ in range(R.choice([1,2,2])):
        if R.random()<.5 and 'sw' in H: S.append(f'loan_write({h}) {{ |q| sw(array_span(q), {s.val(V)}) }};')
        elif 'sr' in H: let(f'loan_read({h}) {{ |q| sr(array_span(q), {s.val(V)}) }}')
def arr(s,S,V,let,idx,get):
    h=f'k{s.new()}'; S.append(f'let {h} = Array<u8,4> {{ {", ".join(s.val(V) for _ in range(4))} }};'); steps(s,S,V,let,h); let(f'loan_read({h}) {{ |q| read(element(array_span(q), usize({s.R.randrange(4)}))) }}'); far(s,S,V)
def heap(s,S,V,let,idx,get):
    h=f'h{s.new()}'; S.append(f'let {h} = match try_heap_array<u8>(usize({s.R.choice([3,4,6])})) {{ None => {{ return u8(0); }}, Some(z) => {{ z }}, }};'); steps(s,S,V,let,h)
    if 'hp' in s.have: g=f'h{s.new()}'; S.append(f'let {g} = hp({h}, {s.val(V)});'); h=g
    i=idx(); let(f'loan_read({h}) {{ |q| let s = array_span(q); {get("s",i)} }}'); S.append(f'release_heap({h});'); far(s,S,V)
def program(R):
    P={}; R.c_used=R.random()<.3   # where C is called, B's tool goes by everything that is run together: most programs must do without
    for f in ORDER:
        if f in('go','vl') or R.random()<.75: P[f]=G(R,f,set(P)).body()
    return P
def edit(R,P):
    Q=copy.deepcopy(P); W=[f for f in('wr','cp','sw','hp') if f in P]; f=R.choice(W) if W and R.random()<.6 else R.choice(list(P)); before=set(list(P)[:list(P).index(f)]); k=R.random(); B=Q[f]
    if k<.35: Q[f]=G(R,f,before).body(); return 'body',f,Q
    i=R.randrange(len(B)); t=B[i]
    if k<.7:
        m=[*re.finditer(r'u8\((\d)\)',t)]
        if not m: return None
        m=R.choice(m); B[i]=t[:m.start(1)]+str(R.choice([2,3,5,8,12,40]))+t[m.end(1):]; return 'constant',f,Q
    if k<.85:
        m=[*re.finditer(r'@([ab])\b|usize\(([0-3])\)\)\)',t)]
        if not m: return None
        m=R.choice(m); B[i]=t[:m.start()]+('@'+'ba'['ab'.index(m[1])] if m[1] else f'usize({R.randrange(4)})))')+t[m.end():]; return 'field',f,Q
    if re.match(r'(store|loan_write|put|assert|if)',t) and i<len(B)-1: B.pop(i); return 'statement gone',f,Q
    j=[j for j in range(len(B)-1) if re.match(r'(store|loan_write|put)',B[j])]
    if len(j)<2: return None
    a,b=R.sample(j,2); B[a],B[b]=B[b],B[a]; return 'order',f,Q
def source(P,mark=False):
    n=[0]; names={}
    def m(f,S):
        out=[]; k=0
        for t in S:
            if t.startswith('assert'):
                if mark: out.append(f'hit(u8({n[0]}));')
                names[n[0]]=(f,k); n[0]+=1; k+=1
            out.append(t)
        return ' '.join(out)
    s=TOP+('unchecked extern(c) fn hit(n: u8) -> unit;\n' if mark else '')+''.join(f'{"export(c) " if f in("go","also") else ""}fn {f}{SIG[f]} {{ {m(f,S)} }}\n' for f,S in P.items()); return s,names
DRV='''#include <stdio.h>
#include <setjmp.h>
#include <signal.h>
#include <stdlib.h>
#include "l.h"
static uint8_t kept,last;static sigjmp_buf J;
void put(uint8_t n){kept=n;} uint8_t get(void){return kept;} void hit(uint8_t n){last=n;}
static void on(int s){siglongjmp(J,1);}
static const uint8_t V[]={0,1,2,3,4,5,7,8,9,12,20,255};
#define T(...) kept=0;if(!sigsetjmp(J,1)){__VA_ARGS__;}else bad[last]=1;
int main(void){static char bad[256];int s[]={SIGABRT,SIGILL,SIGTRAP,SIGFPE,SIGSEGV};for(int i=0;i<5;i++)signal(s[i],on);
for(int i=0;i<12;i++)for(int j=0;j<12;j++){T(go(V[i],V[j])) ALSO for(int k=0;k<12;k+=5){T(go(V[k],V[i]);go(V[i],V[j])) BOTH}}
for(int i=0;i<256;i++)if(bad[i])printf("%d\\n",i);}
'''
def truth(P,D):
    s,names=source(P,True); open(D+'/t.nl','w').write(s); open(D+'/t.h','w').write('#include <stdint.h>\nvoid put(uint8_t n);uint8_t get(void);void hit(uint8_t n);\n')
    for f in os.listdir(D):
        if re.match(r'l.*\.[ch]$',f): os.remove(D+'/'+f)
    q=subprocess.run([N,'--emit-c-library','l','t.nl','--c-header','t.h'],cwd=D,capture_output=True,text=True)
    if q.returncode: return 'no C '+q.stderr[:200]
    al='also' in P; open(D+'/m.c','w').write(DRV.replace('ALSO','T(also(V[i],V[j]))' if al else '').replace('BOTH','T(also(V[k],V[i]);go(V[i],V[j])) T(go(V[k],V[i]);also(V[i],V[j]))' if al else ''))
    q=subprocess.run('gcc -std=gnu17 -O0 -w -I. m.c l*.c -o m && ./m',shell=True,cwd=D,capture_output=True,text=True)
    return {names[int(x)] for x in q.stdout.split()} if q.returncode==0 else 'C '+q.stderr[:300]
def one(seed):
    R=random.Random(seed); t=collections.Counter(); wrong=[]
    with tempfile.TemporaryDirectory() as D:
        H=D+'/promise.h'; open(H,'w').write('get: what the last put was given\n')
        for _ in range(40):
            P=program(R); mode=R.choice(['check','check','assume']); p=D+'/old.nl'; open(p,'w').write(source(P)[0]); O=A.record(N,p,mode,[H])
            if O['accepted']: break
            t['refused programs']+=1; t['why '+str((O['refused'] or [''])[0])[-110:]]+=1
        else: return t,wrong
        old=truth(P,D)
        if isinstance(old,str): t['TRUTH FAILED '+old]+=1; return t,wrong
        t['programs']+=1; t['asserts that stop before']+=len(old)
        if mode=='assume' and old: mode='check'; O=A.record(N,p,mode,[H])
        for _ in range(ED):
            e=edit(R,P)
            if not e: continue
            what,g,Q=e; q=D+'/new.nl'; open(q,'w').write(source(Q)[0]); X=A.record(N,q,mode,[H])
            if not X['accepted']: t['refused edits']+=1; continue
            new=truth(Q,D)
            if isinstance(new,str): t['TRUTH FAILED '+new]+=1; continue
            t['edits '+mode]+=1; t['edit '+what]+=1; nth=collections.Counter()
            for r in sorted((r for r in A.diff(O,X)['rows'] if r['operation']=='assert'),key=lambda r:r['index']):
                k=(r['function'],nth[r['function']]); nth[r['function']]+=1; t['rows']+=1; t['says '+r['after']]+=1
                if k in new and k not in old and not(r['function']==g and what in('body','statement gone')):
                    t['must not continue']+=1
                    if r['after']=='continues': wrong.append((seed,mode,what,g,k)); OUT and(os.makedirs(OUT,exist_ok=True),open(f'{OUT}/{seed}-{len(wrong)}-old.nl','w').write(source(P)[0]),open(f'{OUT}/{seed}-{len(wrong)}-new.nl','w').write(source(Q)[0]))
                elif r['function']!=g: t['others that may continue']+=1; t['others that do']+=r['after']=='continues'
    return t,wrong
if __name__=='__main__':
    C=collections.Counter(); W=[]
    with ProcessPoolExecutor(4) as x:
        for t,w in x.map(one,range(SEED,SEED+PR)): C+=t; W+=w
    for k,v in sorted(C.items(),key=lambda x:(x[0][:3]=='why',-x[1]))[:45]: print(v,k)
    print('WRONG CONTINUES',len(W),W[:8])
