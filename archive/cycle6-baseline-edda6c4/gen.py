"""Cycle 6 baseline for stage B of #2429: the same doubly linked insertion, removal and release, written with different node shapes.
Usage: gen.py COMPILER [native]"""
import subprocess,sys,os,itertools,collections
N=sys.argv[1]; NAT='native' in sys.argv; here=os.path.dirname(os.path.abspath(__file__))
VAL={'u8':['u8(11)','u8(22)','u8(33)','u8(44)'],'u16':['u16(1100)','u16(2200)','u16(3300)','u16(4400)'],'bool':['true','false','true','false'],'usize':['usize(7)','usize(8)','usize(9)','usize(10)']}
class V:
    def __init__(s,fields,link='nx pv',nodes=3,pre='',alloc=None,free=None,name='Node',shared=True):
        s.f=fields; s.nx,s.pv=(link.split()+[None])[:2]; s.n=nodes; s.pre=pre; s.name=name; s.alloc=alloc or list(range(nodes)); s.free=free or list(range(nodes))[::-1]
        s.pay=[(n,t) for n,t in fields if t!='L']
    def decl(s): return s.pre+f"struct {s.name} {{ "+', '.join(f"{n}: "+(f"Option<ptr<{s.name}>>" if t=='L' else t) for n,t in s.f)+" }\n"
    def init(s,i):
        k=collections.Counter(); r=[]
        for n,t in s.f:
            if t=='L': r.append(f"{n}: Option<ptr<{s.name}>>::None")
            else: r.append(f"{n}: {VAL[t][(i+k[t])%4]}"); k[t]+=1
        return ', '.join(r)
    def want(s,i):
        k=collections.Counter(); r={}
        for n,t in s.pay: r[n]=(t,VAL[t][(i+k[t])%4]); k[t]+=1
        return r
    def setl(s,i,f,j):
        s.t+=1; v=f"Option<ptr<{s.name}>>::"+('None' if j is None else f'Some(p{j})'); return f"let w{s.t} = loan_read(d) {{ |s| let w = ref_from_ptr(write, p{i}, s); replace(w@{f}, {v}) }};\n"
    def rel(s,i,d='d'): return f"let e{i} = loan_exclusive_read({d}) {{ |z| destroy(p{i}, z) }}; let r{i} = erase_slot<{s.name}>(e{i}); deallocate(a{i}, r{i});\n"
    def chk(s,i):
        o=''
        for f,(t,v) in s.want(i).items():
            s.t+=1; o+=f"let c{s.t} = loan_read(d) {{ |s| let r = ref_from_ptr(read, p{i}, s); read(r@{f}) }};\n"
            o+= (f"if (c{s.t}) {{ assert({v}); unit }} else {{ assert({'false' if v=='true' else 'true'}); unit }};\n" if t=='bool' else f"assert(c{s.t} == {v});\n")
        return o
    def follow(s,i,f,j):
        """read node i's link f and look at node j through it"""
        s.t+=1; k=s.t; o=f"let l{k} = loan_read(d) {{ |s| let r = ref_from_ptr(read, p{i}, s); read(r@{f}) }};\n"
        if j is None: return o+f"match l{k} {{ None => {{ unit }}, Some(q) => {{ assert(false); unit }}, }};\n"
        ps=[(n,t) for n,t in s.pay if t!='bool']
        if not ps: return o+f"match l{k} {{ None => {{ assert(false); unit }}, Some(q) => {{ unit }}, }};\n"
        n,t=ps[0]; v=s.want(j)[n][1]; z={'u8':'u8(0)','u16':'u16(0)','usize':'usize(0)'}[t]
        return o+f"let m{k} = match l{k} {{ None => {{ {z} }}, Some(q) => {{ loan_read(d) {{ |s| let r = ref_from_ptr(read, q, s); read(r@{n}) }} }}, }};\nassert(m{k} == {v});\n"
    def main(s,body=None,free=True):
        s.t=0; first=s.alloc[0]
        def nest(k):
            if k==len(s.alloc): return (body(s) if body else s.work())+(''.join(s.rel(i) for i in s.free)+"finalize_domain(d);\n" if free else '')+'unit'
            i=s.alloc[k]; back=''.join(s.rel(j) for j in s.alloc[:k][::-1])+('finalize_domain(d); ' if k else '')
            return f"match try_allocate_one<{s.name}>() {{ None => {{ {back}unit }}, Some(g{i}) => {{\n"+('let d = lifetime_domain();\n' if k==0 else '')+f"let OneBacking {{ allocation, raw }} = g{i}; let a{i} = allocation; let s{i} = into_slot<{s.name}>(raw);\nlet p{i} = loan_read(d) {{ |s| initialize(s{i}, {s.name} {{ {s.init(i)} }}, s) }};\n"+nest(k+1)+" }, }"
        return s.decl()+"fn main() -> unit {\n"+nest(0)+"\n}\n"
    def work(s):
        n=s.n; o=''
        for i in range(n-1):
            o+=s.setl(i,s.nx,i+1)+(s.setl(i+1,s.pv,i) if s.pv else '')
        for i in range(n): o+=s.chk(i)
        for i in range(n): 
            o+=s.follow(i,s.nx,i+1 if i+1<n else None)+(s.follow(i,s.pv,i-1 if i else None) if s.pv else '')
        if n>2:                                  # take node 1 out
            o+=s.setl(0,s.nx,2)+(s.setl(2,s.pv,0) if s.pv else '')+s.setl(1,s.nx,None)+(s.setl(1,s.pv,None) if s.pv else '')
            o+=s.follow(0,s.nx,2)+(s.follow(2,s.pv,0) if s.pv else '')+s.follow(1,s.nx,None)
            for i in range(n): o+=s.chk(i)
        return o
L='L'; base=[('nx',L),('pv',L),('v','u8')]
P={
 'one-link-u8':V([('nx',L),('v','u8')],'nx',2),
 'base':V(base),
 'payload-first':V([('v','u8'),('nx',L),('pv',L)]),
 'payload-between':V([('nx',L),('v','u8'),('pv',L)]),
 'links-swapped':V([('pv',L),('nx',L),('v','u8')]),
 'payload-none':V([('nx',L),('pv',L)]),
 'payload-two-u8':V([('nx',L),('pv',L),('v','u8'),('w','u8')]),
 'payload-around':V([('v','u8'),('nx',L),('pv',L),('w','u8')]),
 'payload-u16':V([('nx',L),('pv',L),('v','u16')]),
 'payload-usize':V([('nx',L),('pv',L),('v','usize')]),
 'payload-bool':V([('nx',L),('pv',L),('v','bool')]),
 'payload-mixed':V([('b','bool'),('nx',L),('h','u16'),('pv',L),('v','u8')]),
 'names-musl':V([('next',L),('prev',L),('payload','u8')],'next prev'),
 'names-other':V([('succ',L),('pred',L),('tag','u8')],'succ pred'),
 'names-type':V(base,name='Element'),
 'extra-decls':V(base,pre='struct Unused { a: u8, b: u16 }\nsum Side { Left, Right(u8) }\n'),
 'two-nodes':V(base,nodes=2),
 'four-nodes':V(base,nodes=4),
 'alloc-reversed':V(base,alloc=[2,1,0]),
 'free-forward':V(base,free=[0,1,2]),
 'free-middle':V(base,free=[1,2,0]),
 'combined':V([('h','u16'),('pred',L),('b','bool'),('succ',L),('t','u8')],'succ pred',4,pre='struct Unused { a: u8 }\n',alloc=[3,0,2,1],free=[2,0,3,1],name='Item'),
 'one-link-payload-first':V([('v','u8'),('nx',L)],'nx',2),
 'one-link-two-u8':V([('nx',L),('v','u8'),('w','u8')],'nx',2),
 'one-link-u16':V([('nx',L),('v','u16')],'nx',2),
 'one-link-none':V([('nx',L)],'nx',2),
}
def follow_after(bad):
    def b(s):
        o=s.setl(0,s.nx,1)+s.setl(1,s.pv,0)
        return o+bad(s)
    return b
sh=lambda **k:V(base,**k)
def neg_stale(s):   # node 1 is freed while node 0 still links to it, then followed
    o=s.setl(0,s.nx,1)+s.rel(1)+s.follow(0,s.nx,1); s.free=[2,0]; return o
def pos_stale(s):   # the same, but the link is only copied and overwritten
    s.t+=1; o=s.setl(0,s.nx,1)+s.rel(1)+f"let k = loan_read(d) {{ |s| let r = ref_from_ptr(read, p0, s); read(r@{s.nx}) }};\n"+s.setl(0,s.nx,2)+s.follow(0,s.nx,2); s.free=[2,0]; return o
def neg_double(s): s.free=[2,1,0]; return s.setl(0,s.nx,1)+s.rel(2)
def neg_leak(s): s.free=[2,0]; return s.setl(0,s.nx,1)
def neg_domain(s): return s.setl(0,s.nx,1)+"let d2 = lifetime_domain(); let bad = loan_read(d2) { |s| let r = ref_from_ptr(read, p0, s); read(r@v) }; finalize_domain(d2);\n"
def neg_early(s): return s.setl(0,s.nx,1)+"finalize_domain(d);\n"
def neg_half(s):    # only one side is unlinked before release
    o=''.join(s.setl(i,s.nx,i+1)+s.setl(i+1,s.pv,i) for i in range(2))+s.setl(0,s.nx,2)+s.rel(1)+s.follow(2,s.pv,1); s.free=[2,0]; return o
Q={'copy-stale-link':('ok',V(base),pos_stale),'follow-stale-link':('P3-STALE-POINTER',V(base),neg_stale),'half-unlink':('P3-STALE-POINTER',V(base),neg_half),
   'double-free':('P3-STALE-POINTER P3-USE-AFTER-CONSUME',V(base),neg_double),'leak':('P5-SCOPE-OBLIGATION P3-GOVERNED-ROOTS-LIVE',V(base),neg_leak),'other-domain':('ALLOCATED-DOMAIN-MISMATCH P3-DOMAIN-MISMATCH',V(base),neg_domain),'early-finalize':('P3-GOVERNED-ROOTS-LIVE',V(base),neg_early)}
def check(p):
    q=subprocess.run([N,p],capture_output=True,text=True); e=q.stderr; return q.returncode,(e[e.find('['):e.find(']')+1] if q.returncode else ''),q.stdout,e[:140].strip()
WR=os.path.join(here,'wrap.c')
open(WR,'w').write('''#include <stdio.h>
#include <stdlib.h>
void*__real_malloc(size_t);void __real_free(void*);static long n;static void*p[256];static int a,l,L[256];
static void __attribute__((destructor)) rep(void){fprintf(stderr,"%ld:",n);for(int i=0;i<l;i++)fprintf(stderr,"%d,",L[i]);for(int i=0;i<a;i++)if(p[i])fprintf(stderr,"LEAK%d",i);}
void*__wrap_malloc(size_t s){n++;long k=atol(getenv("FAILN"));int f=atoi(getenv("FAILAFTER"));if(k&&(f?n>=k:n==k))return 0;return p[a++]=__real_malloc(s);}
void __wrap_free(void*q){if(!q)return;for(int i=a;i--;)if(p[i]==q){p[i]=0;L[l++]=i;__real_free(q);return;}fprintf(stderr,"BADFREE");abort();}
''')
def native(c,v,k):
    for opt in(['-O0'],['-O2'],['-O1','-fsanitize=address,undefined']):
        b=os.path.join(here,'x'); open(b+'.c','w').write(c)
        g=subprocess.run(['gcc-14','-std=c17','-Wall','-Wextra','-Wpedantic','-Werror',*opt,'-Wl,--wrap=malloc,--wrap=free',b+'.c',WR,'-o',b],capture_output=True,text=True)
        if g.returncode: return 'CC '+g.stderr[:200]
        for f in range(v.n+1):
            for after in((0,) if f==0 else(0,1)):
                r=subprocess.run([b],env=dict(os.environ,FAILN=str(f),FAILAFTER=str(after)),capture_output=True,text=True)
                if f==0: want=f'{v.n}:'+''.join(f'{v.alloc.index(i)},' for i in v.free)
                else: want=f'{f}:'+''.join(f'{i},' for i in range(f-2,-1,-1))
                if r.returncode or r.stderr.strip()!=want: return f'RUN {opt} fail={f} rc={r.returncode} {r.stderr[:80]} want {want}'
    return 'native'
if __name__=='__main__':
    ok=0
    for k,v in P.items():
        p=f'{here}/pos/{k}.nl'; open(p,'w').write(v.main()); c,d,o,e=check(p); r=native(o,v,k) if c==0 and NAT else ('CHECK+C17' if c==0 else d); ok+=c==0
        print(f'{k:24}{r}'+(('   '+e[e.find(':')+1:][:110]) if c else ''))
    print('positives accepted',ok,'of',len(P))
    for k,(w,v,f) in Q.items():
        p=f'{here}/neg/{k}.nl'; open(p,'w').write(v.main(f)); c,d,o,e=check(p); print(f'{k:24}{d or "accepted":34} want {w}  {"OK" if (c==0)==(w=="ok") and (c==0 or d[1:-1] in w.split()) else "-"}')
