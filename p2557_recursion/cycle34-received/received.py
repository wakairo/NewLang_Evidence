"""received.py SEED N COMPILER [OLD]: random bodies that use received owners of a ptr in loops, arms and blocks. Each one is checked in
four places: in the function that allocates, and cut out into a function that takes the Claim, its parts, or the sum. What is accepted
becomes C and runs with ASan, UBSan and a count of what is left. WRONG: the run stops. SPLIT: the place changes the answer."""
import sys,random,collections,subprocess,tempfile,re,os
from concurrent.futures import ThreadPoolExecutor
H=open(os.environ['F2665']+'/match-changed-no-c.nl').read(); H=H[:H.index('export(c)')]+'struct Cell { x: u8 }\nfn put(p: ptr<Letter>, l: ref<read,LifetimeDomain>, v: u8) -> unit { let w = ref_from_ptr(write, p, l); store(w@seal, v) }\nfn get(p: ptr<Letter>, l: ref<read,LifetimeDomain>) -> u8 { let w = ref_from_ptr(read, p, l); read(w@seal) }\n'
class G:
    def __init__(s,seed): s.r=random.Random(seed); s.n=0; s.mix=s.r.random()<.6
    def nm(s,p): s.n+=1; return p+str(s.n)
    def dom(s,o,O): return s.r.choice(O)[2] if s.r.random()<float(os.environ.get('MIX','.02')) else o[2]
    def val(s,V):
        if s.r.random()<.55 or not V: return f'u8({s.r.choice([0,1,2,3,3,7,200])})'
        return s.r.choice(V)
    def block(s,O,V,d,loop,n):
        r=s.r; V=list(V); out=''; O=list(O)
        for _ in range(n):
            k=r.random(); i=r.randrange(len(O)); o=O[i]; D=s.dom(o,O)
            if s.mix and r.random()<.35:
                j=r.randrange(4)
                if j==0: out+=f'store(o@x, {s.val(V)}); '
                elif j==1: v=s.nm('v'); out+=f'let {v} = read(o@x); '; V.append(v)
                elif j==2: out+=f'store(element(sp, usize({r.choice([0,1,2,3])})), {s.val(V)}); '
                else: v=s.nm('v'); out+=f'let {v} = read(element(sp, usize({s.val(V)}))); '; V.append(v)
                continue
            if k<.2: out+=f'loan_read({D}) {{ |s| let w = ref_from_ptr(write, {o[0]}, s); store(w@seal, {s.val(V)}) }}; '
            elif k<.28: out+=f'loan_read({D}) {{ |s| put({o[0]}, s, {s.val(V)}) }}; '
            elif k<.42: v=s.nm('v'); out+=f'let {v} = loan_read({D}) {{ |s| let w = ref_from_ptr(read, {o[0]}, s); read(w@seal) }}; '; V.append(v)
            elif k<.47: v=s.nm('v'); out+=f'let {v} = loan_read({D}) {{ |s| get({o[0]}, s) }}; '; V.append(v)
            elif k<.6 and V:
                v=r.choice(V); z=s.nm('z'); a=f'loan_read(t) {{ |q| read(element(array_span(q), usize({v}))) }}'
                out+=f'let {z} = '+(a if r.random()<.5 else f'if ({v} < u8(4)) {{ {a} }} else {{ u8(1) }}')+'; '
            elif k<.66 and not loop:
                e,x=s.nm('ne'),s.nm('nr'); out+=f'let {e} = loan_exclusive_read({D}) {{ |w| destroy({o[0]}, w) }}; let {x} = loan_read({o[2]}) {{ |s| initialize({e}, Letter {{ seal: {s.val(V)} }}, s) }}; '
                O[i]=(x,o[1],o[2])
            elif k<.80 and d:
                i2,z=s.nm('ix'),s.nm('x'); m=r.choice(['d','u8(3)','u8(2)'])
                b=s.block(O,V+[i2],d-1,True,r.randint(1,3)); w=''
                if r.random()<.3: w=f'if ({s.val(V)} == u8({r.randint(0,3)})) {{ {r.choice(["break u8(1);",f"continue({i2} + u8(1));"])} }} else {{ unit }}; '
                lp=f'loop ({i2} = u8(0)) {{ if ({i2} >= {m}) {{ break {r.choice([i2,"u8(0)"])}; }} else {{ unit }}; {w}{b}continue({i2} + u8(1)); }}'
                out+=f'let {z} = {lp}; '; V.append(z)
            elif k<.9 and d: out+=f'if ({s.val(V)} < {s.val(V)}) {{ {s.block(O,V,d-1,loop,r.randint(1,2))}unit }} else {{ {s.block(O,V,d-1,loop,r.randint(0,2))}unit }}; '
            elif d and not loop and False: pass
        s.O=O
        return out
def prog(seed):
    g=G(seed); two=g.r.random()<.4; O=[('r1','m1','u1')]+([('r2','m2','u2')] if two else [])
    b='let t = Array<u8,4> { u8(1), u8(2), u8(3), u8(4) }; '+g.block(O,['d'] if g.r.random()<.3 else [],2,False,g.r.randint(2,5)); O2=g.O
    C=lambda o: f'Claim {{ root: {o[0]}, room: {o[1]}, rule: {o[2]} }}'
    end=''.join(f'let y{i} = shut({C(o)}); ' for i,o in enumerate(O2))+'y0'
    op=''.join(f'let Claim {{ root: r{i}, room: m{i}, rule: u{i} }} = a{i}; ' for i in range(1,len(O)+1)); n=len(O)
    ps=', '.join(f'a{i}: Claim' for i in range(1,n+1)); pq=', '.join(f'r{i}: ptr<Letter>, m{i}: Allocation, u{i}: LifetimeDomain' for i in range(1,n+1))
    al=', '.join(f'a{i}' for i in range(1,n+1)); aq=', '.join(f'r{i}, m{i}, u{i}' for i in range(1,n+1))
    def go(x,pre=''):
        y=f'match open(u8(3)) {{ Vacant => {{ shut(a1) }}, Sealed(a2) => {{ {x} }}, }}' if two else x
        return H+pre+f'export(c) fn go(d: u8) -> u8 {{ match open(u8(2)) {{ Vacant => {{ u8(0) }}, Sealed(a1) => {{ {y} }}, }} }}\nfn main() -> unit {{ unit }}\n'
    M=', o: ref<write,Cell>, sp: span<write,u8>' if g.mix else ''; m=', o, array_span(g)' if g.mix else ''
    W=(lambda x: 'let c0 = Cell { x: u8(1) }; let t2 = Array<u8,4> { u8(1), u8(2), u8(3), u8(3) }; let res = loan_write(c0) { |o| loan_write(t2) { |g| '+x+' } }; let la = loan_read(t2) { |q| read(element(array_span(q), usize(1))) }; if (c0@x < la) { res } else { c0@x }') if g.mix else (lambda x: x)
    I=op+('let sp = array_span(g); ' if g.mix else '')
    o=[('in',go(W(I+b+end))),('claim',go(W(f'cut({al}, d{m})'),f'fn cut({ps}, d: u8{M}) -> u8 {{ {op}{b}{end} }}\n')),('parts',go(W(op+f'cut({aq}, d{m})'),f'fn cut({pq}, d: u8{M}) -> u8 {{ {b}{end} }}\n'))]
    S=lambda x,n=1: f'match h{n} {{ Vacant => {{ u8(0) }}, Sealed(a{n}) => {{ {x} }}, }}'
    if not two:
        o.append(('sum',go(W(f'cut(Cabinet::Sealed(a1), d{m})'),f'fn cut(h1: Cabinet, d: u8{M}) -> u8 {{ {S(op+b+end)} }}\n')))
        o.append(('back',go(W(f'close(cut(Cabinet::Sealed(a1), d{m}))'),f'fn cut(h1: Cabinet, d: u8{M}) -> Cabinet {{ match h1 {{ Vacant => {{ Cabinet::Vacant }}, Sealed(a1) => {{ {op}{b}Cabinet::Sealed({C(O2[0])}) }}, }} }}\n')))
    else:
        o.append(('sum+claim',go(W(f'cut(Cabinet::Sealed(a1), a2, d{m})'),f'fn cut(h1: Cabinet, a2: Claim, d: u8{M}) -> u8 {{ match h1 {{ Vacant => {{ shut(a2) }}, Sealed(a1) => {{ {op}{b}{end} }}, }} }}\n')))
        o.append(('sums',go(W(f'cut(Cabinet::Sealed(a1), Cabinet::Sealed(a2), d{m})'),f'fn cut(h1: Cabinet, h2: Cabinet, d: u8{M}) -> u8 {{ match h1 {{ Vacant => {{ close(h2) }}, Sealed(a1) => {{ match h2 {{ Vacant => {{ shut(a1) }}, Sealed(a2) => {{ {op}{b}{end} }}, }} }}, }} }}\n')))
    return o
DRV='''#include "x.h"
#include <stdio.h>
#include <stdlib.h>
static int left=-1; static long live; void*__real_malloc(size_t); void*__real_calloc(size_t,size_t); void __real_free(void*);
void*__wrap_malloc(size_t n){ if(left==0){left=-1;return 0;} if(left>0)left--; void*p=__real_malloc(n); if(p)live++; return p;}
void*__wrap_calloc(size_t a,size_t n){ if(left==0){left=-1;return 0;} if(left>0)left--; void*p=__real_calloc(a,n); if(p)live++; return p;}
void __wrap_free(void*p){ if(p)live--; __real_free(p);}
int main(void){ for(int f=-1;f<3;f++) for(int q=0;q<6;q++){ left=f; live=0; unsigned r=go((unsigned char)(q==5?255:q)); left=-1; if(live)return 9; if(f==-1)printf("%u ",r);} return 0; }'''
def code(k,f,d):
    a=subprocess.run([k,'--check',f],capture_output=True,text=True); c='' if a.returncode==0 else (re.search(r'\[([A-Z0-9-]+)\]',a.stderr) or ['','?'+str(a.returncode)])[1]
    b=subprocess.run([k,'--emit-c-library',d,f],capture_output=True,text=True); return c,('' if b.returncode==0 else (re.search(r'\[([A-Z0-9-]+)\]',b.stderr) or ['','?'])[1])
def one(a):
    seed,K,runs=a; R=[]
    for n,t in prog(seed):
        with tempfile.TemporaryDirectory(dir='/dev/shm') as d:
            open(d+'/x.nl','w').write(t); os.mkdir(d+'/o'); c=[code(k,d+'/x.nl',d+'/o/x') if i==0 else code(k,d+'/x.nl',d+'/old') for i,k in enumerate(K)]; r=''
            if runs and not c[0][1]:
                open(d+'/o/d.c','w').write(DRV); z=subprocess.run(['gcc-14','-O0','-w','-fsanitize=address,undefined','-fno-sanitize-recover=all','-Wl,--wrap=malloc,--wrap=calloc,--wrap=free','x.c','d.c','-o','d'],cwd=d+'/o',capture_output=True,text=True)
                if z.returncode: r='BADC'
                else: e=subprocess.run([d+'/o/d'],capture_output=True,text=True,timeout=30); r=e.stdout if e.returncode==0 else 'STOP '+str(e.returncode)
            R.append((n,c,r))
    return seed,R
if __name__=='__main__':
    s0,N=int(sys.argv[1]),int(sys.argv[2]); K=[a for a in sys.argv[3:] if a!='--check-only']; runs='--check-only' not in sys.argv; C=collections.defaultdict(list)
    with ThreadPoolExecutor(4) as p:
        for s,R in p.map(one,[(s,K,runs) for s in range(s0,s0+N)]):
            base=R[0][1][0][0]; ran={r for _,c,r in R if r}
            if len(ran)>1: C['WRONG values differ'].append(s)
            for n,c,r in R:
                C[f'{n} '+(c[0][0] or 'ok')].append(s)
                if 'STOP' in r or r=='BADC': C['WRONG '+r].append((s,n))
                if c[0][0]!=c[0][1]: C[f'MISMATCH {c[0]}'].append((s,n))
                if (c[0][0]=='')!=(base==''): C[f'SPLIT {n} {base or "ok"} -> {c[0][0] or "ok"}'].append(s)
                if len(c)>1 and (c[0][0]=='')!=(c[1][0]==''): C[f'NEW {n} {c[1][0] or "ok"} -> {c[0][0] or "ok"}'].append(s)
    for k,v in sorted(C.items()): print(k,len(v),v[:4])
if __name__=='__main__' and False: pass
