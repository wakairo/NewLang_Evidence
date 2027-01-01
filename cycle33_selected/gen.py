"""Random owner selections. Each program has main calling f with constants and is good unless a mutation says bad.
usage: gen.py newlangc N [seed]"""
import random,sys,subprocess,tempfile,os,re,collections
from concurrent.futures import ThreadPoolExecutor
PRE='''struct Letter { seal: u8, mark: u8 }
struct Claim { root: ptr<Letter>, room: Allocation, rule: LifetimeDomain, tag: u8 }
sum Cabinet { Vacant, Refused(u8), Sealed(Claim), }
fn shut(c: Claim) -> u8 {
    let Claim { root, room, rule, tag } = c;
    let old = loan_read(rule) { |s| let r = ref_from_ptr(read, root, s); read(r@seal) };
    let empty = loan_exclusive_read(rule) { |e| destroy(root, e) };
    let raw = erase_slot<Letter>(empty); finalize_domain(rule); deallocate(room, raw); old
}
fn open(v: u8) -> Cabinet {
    match try_allocate_one<Letter>() {
        None => { Cabinet::Refused(v) },
        Some(grant) => {
            let OneBacking { allocation: room, raw } = grant; let place = into_slot<Letter>(raw); let rule = lifetime_domain();
            let root = loan_read(rule) { |s| initialize(place, Letter { seal: v, mark: v }, s) };
            Cabinet::Sealed(Claim { root: root, room: room, rule: rule, tag: v })
        },
    }
}
fn close(c: Cabinet) -> u8 { match c { Vacant => { u8(0) }, Refused(n) => { n }, Sealed(k) => { shut(k) }, } }
fn relay(c: Cabinet) -> Cabinet { c }
struct Count { n: u8, m: u8 }
'''
class G:
    def __init__(s,r): s.r=r; s.n=0; s.fns=[]; s.bad=None
    def nm(s,p='v'): s.n+=1; return f'{p}{s.n}'
    def cond(s): return s.r.choice(['p == u8(1)','q < u8(3)','p < q','{ let c0 = p; c0 } == q','p == u8(1) && q == u8(2)','q == u8(0) || p < u8(2)'])
    def wr(s):
        k=s.r.random()
        if not s.count or k<.5: return ''
        return f'loan_write(cnt) {{ |w| store(w@{s.r.choice("nm")}, u8({s.r.randrange(9)})) }}; '
    def noise(s):
        return s.r.choice(['','',f'let {s.nm("z")} = u8(1); ',f'let {s.nm("z")} = if (p < u8(4)) {{ u8(1) }} else {{ u8(2) }}; '])+s.wr()
    def sel(s,x,y,depth=0):
        'expression choosing x or y (or x / empty when y is None) and ending the rest'
        r=s.r
        if y is None:
            a=f'{s.noise()}{x}'; b=f'let {s.nm("d")} = close({x}); {s.noise()}Cabinet::{r.choice(["Vacant","Refused(u8(7))"])}'
        else:
            a=f'{s.noise()}let {s.nm("d")} = close({y}); {s.noise()}{x}'; b=f'let {s.nm("d")} = close({x}); {y}'
        if r.random()<.5: a,b=b,a
        m=s.mut
        if m=='leak' and y is not None and not s.bad: s.bad=1; a=x; b=f'let {s.nm("d")} = close({x}); {y}'
        if m=='twice' and y is not None and not s.bad: s.bad=1; b=f'let {s.nm("d")} = close({x}); {x}'
        if depth<1 and r.random()<.2 and y is not None and m is None:
            return f'if ({s.cond()}) {{ {a} }} else {{ if ({s.cond()}) {{ {b} }} else {{ let {s.nm("d")} = close({y}); {x} }} }}'
        return f'if ({s.cond()}) {{ {a} }} else {{ {b} }}'
    def body(s,own):
        r=s.r; own=list(own); out=''
        for _ in range(r.randrange(1,5)):
            k=r.random(); out+=s.noise()
            if k<.25 or not own:
                v=s.nm(); out+=f'let {v} = open(u8({r.randrange(1,200)})); '; own.append(v)
            elif k<.8:
                r.shuffle(own); x=own.pop(); y=own.pop() if own and r.random()<.8 else None; v=s.nm()
                if r.random()<.35:
                    f=s.nm('pick'); sv=(s.count,); s.count=False
                    if y is None: s.fns.append(f'fn {f}(a: Cabinet, p: u8, q: u8) -> Cabinet {{ {s.sel("a",None)} }}'); e=f'{f}({x}, p, q)'
                    else: s.fns.append(f'fn {f}(a: Cabinet, b: Cabinet, p: u8, q: u8) -> Cabinet {{ {s.sel("a","b")} }}'); e=f'{f}({x}, {y}, p, q)'
                    s.count=sv[0]
                else: e=s.sel(x,y)
                if r.random()<.2: e=f'relay({e})'
                out+=f'let {v} = {e}; '; own.append(v)
                if s.mut=='stale' and not s.bad: s.bad=1; out+=f'let {s.nm("d")} = close({x}); '
            else:
                x=own.pop(r.randrange(len(own))); out+=f'let {s.nm("d")} = close({x}); '
        r.shuffle(own)
        if s.mut=='drop' and own and not s.bad: s.bad=1; own.pop()
        res=[]
        for x in own: d=s.nm('d'); out+=f'let {d} = close({x}); '; res.append(d)
        return out,res
    def prog(s,mut):
        r=s.r; s.mut=mut; s.count=r.random()<.5; loop=r.random()<.3
        b,res=s.body([])
        t=res[0] if res else 'u8(0)'
        if s.count: b='let cnt = Count { n: u8(0), m: u8(1) }; '+b; t=f'if (loan_read(cnt) {{ |w| read(w@n) }} < u8(9)) {{ {t} }} else {{ u8(1) }}'
        if loop: f=f'fn f(p0: u8, q: u8) -> u8 {{ loop (i = u8(0)) {{ if (i < u8(3)) {{ let p = i; {b} let t = {t}; continue(i + u8(1)); }} else {{ break i; }} }} }}'
        else: f=f'fn f(p: u8, q: u8) -> u8 {{ {b}{t} }}'
        calls=' '.join(f'let m{i}{j} = f(u8({i}), u8({j}));' for i in (0,1,4) for j in (0,2,5))
        return PRE+'\n'.join(s.fns)+'\n'+f+f'\nfn main() -> unit {{ {calls} unit }}\n'
def make(seed):
    r=random.Random(seed); g=G(r); mut=r.choice([None,None,None,'leak','twice','stale','drop']); t=g.prog(mut)
    return t,(mut if g.bad else None)
if __name__=='__main__':
    K=sys.argv[1]; N=int(sys.argv[2]); S=int(sys.argv[3]) if len(sys.argv)>3 else 0
    os.makedirs('gen',exist_ok=True)
    def one(i):
        t,bad=make(S+i); f=f'gen/{S+i}.nl'; open(f,'w').write(t)
        q=subprocess.run([K,'--check',f],capture_output=True,text=True); e=subprocess.run([K,'--emit-c17-to',f[:-3]+'.c',f],capture_output=True,text=True)
        m=re.search(r'\[([A-Z0-9-]+)\]',q.stderr+e.stderr); return f,bad,q.returncode,e.returncode,m.group(1) if m else ''
    c=collections.Counter(); ex={}
    with ThreadPoolExecutor(4) as p:
        for f,bad,a,b,d in p.map(one,range(N)): k=(bad or 'good',a,b,d); c[k]+=1; ex.setdefault(k,[]).append(f)
    for k,v in sorted(c.items(),key=str): print(v,k,ex[k][:3])
