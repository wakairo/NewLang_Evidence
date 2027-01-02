"""loopmix.py NEW [OLD] SEED COUNT: nested loops (1 to 3) that carry an owner, each level with two or three arms: hand it on, take the struct apart and build it again, replace it (a shorter, equal or longer array), go into the next loop, break, return from the function (#2688, #2689, PR 2692).
Every program is checked with its arms as they are, and in the opposite order (the conditions are disjoint, so the meaning is the same): the verdict must not depend on the order. Faults are mixed in (the old owner forgotten, used after, read beyond the shortest length, a Copy member out of its range).
What is accepted is run with sanitizers for n, m in 0..4 and each allocation failing in turn; a bad read, an arithmetic stop or an allocation that is not given back once is a WRONG ACCEPTANCE. With OLD: what is lost."""
import sys,os,re,random,subprocess,tempfile,collections
from concurrent.futures import ThreadPoolExecutor
A=[a for a in sys.argv[1:] if not a.isdigit()]; V=[os.path.abspath(a) for a in A]; SEED,CNT=[int(a) for a in sys.argv[1:] if a.isdigit()]
HEAP='''struct Own { data: HeapArray<u8>, n: u8 }
fn end(o: Own) -> u32 { let Own { data, n } = o; let v = loan_read(data) { |r| let s = array_span(r); if (usize(0) < len(s)) { read(element(s, usize(0))) } else { u8(0) } }; release_heap(data); u32(v) + u32(n) }
'''
PTR='''struct Page { v: u8, k: u8 }
struct Own { at: ptr<Page>, mem: Allocation, life: LifetimeDomain, n: u8 }
fn end(o: Own) -> u32 { let Own { at, mem, life, n } = o; let v = loan_read(life) { |s| let r = ref_from_ptr(read, at, s); read(r@v) }; let e = loan_exclusive_read(life) { |x| destroy(at, x) }; deallocate(mem, erase_slot<Page>(e)); finalize_domain(life); u32(v) + u32(n) }
'''
def program(seed):
    R=random.Random(seed); K=[0]; kind=os.environ.get('KIND') or R.choice(['heap','heap','ptr']); heap=kind=='heap'; bad=R.random()<.45 and not os.environ.get('GOOD'); slip=lambda p:bad and R.random()<p
    F=('data','n') if heap else('at','mem','life','n'); depth=R.choice([1,2,2,3]); lens=[R.choice([4,8])]+[R.choice([4,8,9]) for _ in range(3)]
    if slip(.35): lens[R.randrange(4)]=2
    top=3; 
    def u(): K[0]+=1; return K[0]
    def num(old,iv): return R.choice([old,'u8(2)',f'u8({{ {iv} % usize(6) }})','u8(5)']) if not slip(.12) else R.choice([f'u8({{ {iv} % usize(200) }})',f'{{ {old} % u8(100) }} + u8(1)'])
    def opened(o,k): return 'let Own { '+', '.join(f'{f}: {f}{k}' for f in F)+f' }} = {o}; '
    def built(k,n): return 'Own { '+', '.join(f'{f}: {f}{k}' for f in F[:-1])+f', n: {n} }}'
    def make(o,iv):   # the text of a block that gives a new owner and ends the old one
        k=u(); n=num('u8(1)',iv); e=f'let z{k} = end({o}); ' if not slip(.12) else ''; late=f'let y{k} = end({o}); ' if slip(.06) else ''
        if heap: return f'match try_heap_array<u8>(usize({R.choice(lens)})) {{ None => {{ {o} }}, Some(x{k}) => {{ {e}{late}Own {{ data: x{k}, n: {n} }} }}, }}'
        return f'match try_allocate_one<Page>() {{ None => {{ {o} }}, Some(x{k}) => {{ {e}{late}let OneBacking {{ allocation: mm{k}, raw: ww{k} }} = x{k}; let l{k} = lifetime_domain(); let t{k} = into_slot<Page>(ww{k}); let p{k} = loan_read(l{k}) {{ |s| initialize(t{k}, Page {{ v: u8(7), k: u8(1) }}, s) }}; Own {{ at: p{k}, mem: mm{k}, life: l{k}, n: {n} }} }}, }}'
    def use(o,iv):    # statements that read the owner and give it back under a new name
        k=u(); t=opened(o,k); p=R.random()
        if heap and p<.6: t+=f'let r{k} = loan_read(data{k}) {{ |r| read(element(array_span(r), usize({top if not slip(.15) else 7}))) }}; '
        elif heap: t+=f'loan_write(data{k}) {{ |w| let s = array_span(w); if ({iv} < len(s)) {{ store(element(s, {iv}), u8(3)) }} else {{ unit }} }}; '
        elif p<.6: t+=f'let r{k} = loan_read(life{k}) {{ |s| let r = ref_from_ptr(read, at{k}, s); read(r@v) }}; '
        else: t+=f'loan_read(life{k}) {{ |s| let w = ref_from_ptr(write, at{k}, s); store(w@k, u8(4)) }}; '
        if R.random()<.5: t+=f'let q{k} = n{k} + u8(240); '
        return t+f'let o{k} = {built(k,f"n{k}")}; ',f'o{k}'
    def level(d,o):
        """the text of a loop at depth d that takes the owner o, and that text with the arms the other way round"""
        iv=f'i{d}'; k=f'k{d}'; pre=pr2=''; cur=k
        if R.random()<.5: pre,cur=use(k,iv); pr2=pre
        kinds=['pass','build','replace']+(['inner','inner'] if d<depth else []); arms=R.sample(kinds,2) if d==depth else ['inner']+R.sample(['pass','build','replace'],R.choice([1,2]))
        if slip(.2) or R.random()<.25: arms.append(R.choice(['break','return']))
        R.shuffle(arms); m=len(arms); T=[]
        for a in arms:
            nx=f'continue({iv} + usize(1), '
            if a=='pass': x=y=f'{nx}{cur});'
            elif a=='build': j=u(); x=y=opened(cur,j)+f'{nx}{built(j,num(f"n{j}",iv))});'
            elif a=='replace': j=u(); x=y=f'let g{j} = {make(cur,iv)}; {nx}g{j});'
            elif a=='break': x=y=f'break {cur};'
            elif a=='return': x=y=(f'return end({cur}) + u32(1000);' if not slip(.3) else 'return u32(5);')
            else: j=u(); p,q=level(d+1,cur); x,y=f'let g{j} = {p}; {nx}g{j});',f'let g{j} = {q}; {nx}g{j});'
            T.append((x,y))
        sel=f'{{ {{ {{ {iv} % usize(60) }} + {{ {"m" if d==1 else f"i{d-1}"} % usize(60) }} }} % usize({m}) }}'
        c=lambda i:f's{d} == usize({i})'
        def chain(ix,which):
            t=T[ix[-1]][which]; 
            for i in reversed(ix[:-1]): t=f'if ({c(i)}) {{ {T[i][which]} }} else {{ {t} }}'
            return t
        mk=lambda pre,ix,w:f'loop ({iv} = usize(0), {k} = {o}) {{ if ({iv} >= {"n" if d%2 else "m"}) {{ break {k}; }} else {{ unit }}; {pre}let s{d} = {sel}; {chain(ix,w)} }}'
        r=list(range(m)); return mk(pre,r,0),mk(pr2,r[::-1],1)
    a,b=level(1,'o0'); tail,o=use('z','m') if R.random()<.6 else('','z')
    if heap: first=f'let h0 = match try_heap_array<u8>(usize({lens[0]})) {{ None => {{ return u32(0); }}, Some(x) => {{ x }}, }}; let o0 = Own {{ data: h0, n: u8(5) }};'
    else: first='let g0 = match try_allocate_one<Page>() { None => { return u32(0); }, Some(x) => { x }, }; let OneBacking { allocation: m0, raw: w0 } = g0; let l0 = lifetime_domain(); let t0 = into_slot<Page>(w0); let p0 = loan_read(l0) { |s| initialize(t0, Page { v: u8(9), k: u8(1) }, s) }; let o0 = Own { at: p0, mem: m0, life: l0, n: u8(3) };'
    S=lambda t:(HEAP if heap else PTR)+f'export(c) fn go(n: usize, m: usize) -> u32 {{\n  {first}\n  let z = {t};\n  {tail}end({o})\n}}\n'
    return kind,depth,S(a),S(b)
DRV='''#include <stdio.h>
#include <stdlib.h>
#include "l.h"
static long k,at,live;static int on;void*__real_malloc(size_t);void*__real_calloc(size_t,size_t);void __real_free(void*);
void*__wrap_malloc(size_t n){if(on&&++k==at)return 0;void*p=__real_malloc(n);if(on&&p)live++;return p;}
void*__wrap_calloc(size_t n,size_t m){if(on&&++k==at)return 0;void*p=__real_calloc(n,m);if(on&&p)live++;return p;}
void __wrap_free(void*p){if(on&&p)live--;__real_free(p);}
int main(void){for(size_t n=0;n<5;n++)for(size_t m=0;m<5;m++)for(at=0;at<9;at++){k=live=0;on=1;unsigned r=go(n,m);on=0;printf("%u\\n",r);if(live)return 9;}return 0;}
'''
def run(C,D,s):
    open(D+'/a.nl','w').write(s); p=subprocess.run([C,'--check','a.nl'],cwd=D,capture_output=True,text=True,timeout=120); m=re.search(r'\[([A-Z0-9-]+)\]: ?(.{0,60})',p.stderr)
    return 'ok' if p.returncode==0 else m[1] if m else f'exit {p.returncode}'
def value(C,D):
    for f in os.listdir(D):
        if re.match(r'l.*\.[ch]$',f): os.remove(D+'/'+f)
    q=subprocess.run([C,'--emit-c-library','l','a.nl'],cwd=D,capture_output=True,text=True)
    if q.returncode: return 'NO C '+q.stderr[:100]
    open(D+'/m.c','w').write(DRV); q=subprocess.run('gcc -std=gnu17 -O0 -w -fsanitize=address,undefined -fno-sanitize-recover=all -Wl,--wrap=malloc,--wrap=calloc,--wrap=free -I. m.c l*.c -o m',shell=True,cwd=D,capture_output=True,text=True)
    if q.returncode: return 'C IS BAD '+q.stderr[:200]
    q=subprocess.run(['./m'],cwd=D,capture_output=True,text=True); return q.stdout if q.returncode==0 else f'RAN BADLY {q.returncode} {q.stderr[:200]}'
def one(s):
    kind,d,a,b=program(s)
    with tempfile.TemporaryDirectory() as D:
        x=run(V[0],D,a); va=value(V[0],D) if x=='ok' else ''; y=run(V[0],D,b); vb=value(V[0],D) if y=='ok' else ''; o=run(V[1],D,a) if len(V)>1 else '-'; o2=run(V[1],D,b) if len(V)>1 else '-'
    return s,kind,d,x,y,va,vb,o,o2
if __name__=='__main__':
    R=[*ThreadPoolExecutor(4).map(one,range(SEED,SEED+CNT))]; C=collections.Counter
    print('programs',len(R),'accepted by kind and depth',C((r[1],r[2]) for r in R if r[3]=='ok'),'of',C((r[1],r[2]) for r in R))
    print('WRONG ACCEPTED',[(r[0],r[1],r[2],(r[5] if r[5][:1].isupper() else r[6])[:160]) for r in R if r[5][:1].isupper() or r[6][:1].isupper()][:8])
    d=[(r[0],r[1],r[2],r[3],r[4]) for r in R if (r[3]=='ok')!=(r[4]=='ok')]; print('the order of the arms decides',len(d),d[:12]); print('values differ by order',[r[0] for r in R if r[5] and r[6] and r[5]!=r[6]][:5])
    print('refused with',C((r[1],r[3]) for r in R if r[3]!='ok').most_common(16))
    if len(V)>1: print('LOST',[(r[0],r[3]) for r in R if r[7]=='ok' and r[3]!='ok' or r[8]=='ok' and r[4]!='ok'][:8],'gained',C(r[1] for r in R if r[7]!='ok' and r[3]=='ok'),'order decided in the old one',sum((r[7]=='ok')!=(r[8]=='ok') for r in R))
