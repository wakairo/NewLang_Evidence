"""zends.py NEW OLD SEED COUNT: functions that take `exclusive ref<read,LifetimeDomain>` and end what it governs (#2557, cycle 35).
Every random program is written twice: with the calls (F), and with what the functions do written in their place (I). OLD, which refuses such a parameter, judges I. NEW has to refuse F wherever OLD refuses I, and should accept F where OLD accepts I. NEW must say of I what OLD says.
Three roots, two under d and one under f, with copies of their ptr and a struct that holds two owners; the calls end one, two, either first, through one or two functions, in an arm, in a loop, with a ref alive, after a move of the authority, with the Allocation or the Domain of another. What is accepted is run under ASan and UBSan with every allocation failing in turn."""
import sys,os,re,random,subprocess,tempfile,collections
from concurrent.futures import ThreadPoolExecutor
NEW,OLD=map(os.path.abspath,sys.argv[1:3]); SEED,CNT=map(int,sys.argv[3:5])
E='exclusive ref<read,LifetimeDomain>'
FN=f'''fn loose(y: ptr<N>, a: Allocation, z: {E}) -> unit {{ let e = destroy(y, z); deallocate(a, erase_slot<N>(e)) }}
fn fin(b: B, z: {E}) -> unit {{ let B {{ y, a }} = b; let w = z; let e = destroy(y, w); deallocate(a, erase_slot<N>(e)) }}
fn deep(b: B, z: {E}) -> unit {{ let B {{ y, a }} = b; loose(y, a, z) }}
fn both(a: B, b: B, z: {E}) -> unit {{ fin(a, z); deep(b, z) }}
fn either(c: bool, a: B, b: B, z: {E}) -> unit {{ if (c) {{ fin(a, z); deep(b, z) }} else {{ fin(b, z); fin(a, z) }} }}
fn keep(c: bool, a: B, b: B, z: {E}) -> B {{ if (c) {{ fin(b, z); a }} else {{ deep(a, z); b }} }}
fn slot(b: B, z: {E}) -> S {{ let B {{ y, a }} = b; S {{ e: destroy(y, z), a: a }} }}
'''
K=[0]
def u(): K[0]+=1; return K[0]
def body(y,a,z): k=u(); return f'let e{k} = destroy({y}, {z}); deallocate({a}, erase_slot<N>(e{k}))'
def opened(b,z): k=u(); return f'let B {{ y: yy{k}, a: aa{k} }} = {b}; '+body(f'yy{k}',f'aa{k}',z)
def call(R,own,z):   # (F, I) statement texts that end owners (texts of B)
    n=len(own); c='c' if R.random()<.5 else '{ n < usize(1) }'
    if n==1:
        o=own[0]; p=R.random()
        if p<.35 and isinstance(o,tuple): return f'loose({o[0]}, {o[1]}, {z})',body(*o,z)
        t=o if isinstance(o,str) else f'B {{ y: {o[0]}, a: {o[1]} }}'; return f'{"fin" if p<.7 else "deep"}({t}, {z})',opened(t,z)
    t=[o if isinstance(o,str) else f'B {{ y: {o[0]}, a: {o[1]} }}' for o in own]; p=R.random()
    if p<.4: return f'both({t[0]}, {t[1]}, {z})',opened(t[0],z)+'; '+opened(t[1],z)
    if p<.7: return f'either({c}, {t[0]}, {t[1]}, {z})',f'if ({c}) {{ {opened(t[0],z)}; {opened(t[1],z)} }} else {{ {opened(t[1],z)}; {opened(t[0],z)} }}'
    k=u(); return f'let k{k} = keep({c}, {t[0]}, {t[1]}, {z}); fin(k{k}, {z})',f'let k{k} = if ({c}) {{ {opened(t[1],z)}; {t[0]} }} else {{ {opened(t[0],z)}; {t[1]} }}; '+opened(f'k{k}',z)
def program(seed):
    R=random.Random(seed); K[0]=0; F=[];I=[]; out=lambda f,i=None:(F.append(f),I.append(f if i is None else i)); live=[1,2,3]; dom={1:'d',2:'d',3:'f'}; bad=R.random()<.55
    slip=lambda p:bad and R.random()<p
    if slip(.15): dom[2]='f'
    life=dict(dom); 
    for i in(1,2,3): life[i]=dom[i]
    pre=f'let c1 = y1; let c2 = y2; '
    def own(i):
        j=R.choice([1,2,3]) if slip(.08) else i; return (R.choice([f'y{i}',f'c{i}']) if i<3 else 'y3',f'a{j}')
    def read(i):
        k=u(); out(f'let v{k} = loan_read({life[i] if not slip(.1) else "d"}) {{ |s| let q = ref_from_ptr(read, {R.choice([f"y{i}",f"c{i}"]) if i<3 else "y3"}, s); read(q@v) }}; ')
    def end(ids):
        k=u(); D='d' if slip(.08) else life[ids[0]]; z=f'z{k}'; w=z; pr=''
        if R.random()<.2: w=f'w{k}'; pr=f'let {w} = {z}; '
        f,i=call(R,[own(x) for x in ids],w if not slip(.06) else z); after=''
        if slip(.1): after='; '+(f'loose(y{ids[0]}, a{ids[0]}, {w})'); i2=i+'; '+body(f'y{ids[0]}',f'a{ids[0]}',w); f+=after; i=i2
        q=R.random(); W=lambda t:f'loan_exclusive_read({D}) {{ |{z}| {pr}{t} }}; '
        if slip(.12): out(f'if (c) {{ {W(f)}}} else {{ unit }}; ',f'if (c) {{ {W(i)}}} else {{ unit }}; ')   # one arm only
        elif q<.15: f2,i2=call(R,[own(x) for x in ids],w); out(f'if (c) {{ {W(f)}}} else {{ {W(f2)}}}; ',f'if (c) {{ {W(i)}}} else {{ {W(i2)}}}; ')
        elif slip(.1): out(W(f'loop (i = usize(0)) {{ if (i < n) {{ {f}; continue(i + usize(1)); }} else {{ break unit; }} }}'),W(f'loop (i = usize(0)) {{ if (i < n) {{ {i}; continue(i + usize(1)); }} else {{ break unit; }} }}'))
        elif slip(.12):
            j=R.choice([1,2]); o=lambda t:f'let g{k} = loan_read({R.choice(["d",life[j]])}) {{ |s| let q = ref_from_ptr(read, y{j}, s); {t} read(q@v) }}; '; s=R.getstate(); a=o(W(f)); R.setstate(s); out(a,o(W(i)))
        else: out(W(f),W(i))
    while live:
        if R.random()<.45: read(R.choice([1,2,3]) if slip(.3) else R.choice(live))
        two=[x for x in live if life[x]=='d']
        if len(two)>=2 and R.random()<.6: ids=R.sample(two,2)
        else: ids=[R.choice(live)]
        for x in ids: live.remove(x)
        if not slip(.06): end(ids)
        if slip(.15): read(R.choice([1,2,3]))
    alloc=''; close=''
    for i in(1,2,3): alloc+=f'  let g{i}0 = match try_allocate_one<N>() {{ None => {{ {close}return u8(0); }}, Some(x) => {{ x }}, }}; let OneBacking {{ allocation: a{i}, raw: r{i} }} = g{i}0; let s{i} = into_slot<N>(r{i});\n'; close=f'deallocate(a{i}, erase_slot<N>(s{i})); '+close
    alloc+='  let d = lifetime_domain(); let f = lifetime_domain();\n'+''.join(f'  let y{i} = loan_read({life[i]}) {{ |s| initialize(s{i}, N {{ v: u8({i}), k: u8(9) }}, s) }};\n' for i in(1,2,3))
    T='struct N { v: u8, k: u8 }\nstruct B { y: ptr<N>, a: Allocation }\n'
    mk=lambda L,fn:T+(fn if fn else '')+'export(c) fn go(c: bool, n: usize) -> u8 {\n'+alloc+'  '+pre+'\n  '+'\n  '.join(L)+'\n  finalize_domain(d); finalize_domain(f); u8(7)\n}\n'
    return mk(F,re.sub(r'fn slot.*\n','',FN)),mk(I,'')
DRV='''#include <stdlib.h>
#include "l.h"
static long k,at,live;void*__real_malloc(size_t);void __real_free(void*);void*__wrap_malloc(size_t n){if(++k==at)return 0;void*p=__real_malloc(n);if(p)live++;return p;}void __wrap_free(void*p){if(p)live--;__real_free(p);}
int main(void){for(int c=0;c<2;c++)for(size_t n=0;n<3;n++)for(at=0;at<4;at++){k=live=0;if(go(c,n)!=(at?0:7)||live)return 9;}return 0;}
'''
def chk(C,D,s):
    open(D+'/a.nl','w').write(s); p=subprocess.run([C,'--check','a.nl'],cwd=D,capture_output=True,text=True); m=re.search(r'\[([A-Z0-9-]+)\]',p.stderr); return 'ok' if p.returncode==0 else m[1] if m else f'exit {p.returncode}'
def one(s):
    f,i=program(s)
    with tempfile.TemporaryDirectory() as D:
        oi,ni=chk(OLD,D,i),chk(NEW,D,i); nf=chk(NEW,D,f); ran=''
        if nf=='ok':
            q=subprocess.run([NEW,'--emit-c-library','l','a.nl'],cwd=D,capture_output=True,text=True)
            if q.returncode: ran='NO C'
            else: open(D+'/m.c','w').write(DRV); q=subprocess.run('gcc -std=gnu17 -O0 -w -fsanitize=address,undefined -fno-sanitize-recover=all -Wl,--wrap=malloc,--wrap=free -I. m.c l*.c -o m && ./m',shell=True,cwd=D,capture_output=True,text=True); ran='ran' if q.returncode==0 else 'RAN BADLY '+str(q.returncode)+q.stderr[:200]
    return s,oi,ni,nf,ran
if __name__=='__main__':
    R=[*ThreadPoolExecutor(4).map(one,range(SEED,SEED+CNT))]; C=collections.Counter
    print('programs',len(R),'right (OLD accepts I)',sum(r[1]=='ok' for r in R),'NEW and OLD differ on I',[r for r in R if r[1]!=r[2]][:3])
    print('F accepted, I refused  (WRONG?)',[r for r in R if r[3]=='ok' and r[1]!='ok'][:8]); L=[r for r in R if r[3]!='ok' and r[1]=='ok']; print('F refused, I accepted',len(L),C(r[3] for r in L),[r[0] for r in L[:5]])
    print('run',C(r[4] for r in R)); print('refused: words of I and F',C((r[1],r[3]) for r in R if r[1]!='ok').most_common(30))
