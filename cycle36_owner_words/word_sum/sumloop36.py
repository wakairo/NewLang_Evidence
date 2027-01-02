"""sumloop36.py SEED COUNT COMPILER...: a loop that carries a sum whose variants carry owners. Each turn takes the sum apart and hands on another. Truth comes from running the model for up to five turns on both conditions."""
import sys,random,subprocess,os,re,collections
from concurrent.futures import ThreadPoolExecutor
from sums36 import P
IX='let t@ = Array<u8,4>{u8(1),u8(2),u8(3),u8(4)}; let w@ = loan_read(t@) { |z@| read(element(array_span(z@), v@)) }; '
SEE=lambda r,d:f'let v@ = loan_read({d}) {{ |s@| let q@ = ref_from_ptr(read, {r}, s@); read(q@!k) }}; '
def gen(R):
    V=R.choice(['AB']*4+['ABC','ABD','ABCD','ABE'])
    def act(v):
        if v in 'CD': return [('see' if v=='C' and R.random()<.3 else 'none',0)],R.choice([v]*3+['break'])
        ops=[(R.choice(['none','none','none','see','write','n','write2','stale' if R.random()<.15 else 'none']),R.choice([1,2,9])) for _ in range(R.choice([0,1,1,2]))]
        return ops,R.choice([w for w in V]*4+['break','new','new','leak' if R.random()<.5 else 'A','twice' if R.random()<.5 else 'B'])
    arms={v:(act(v),act(v) if R.random()<.3 else None) for v in V}
    out={v:R.choice(['ok']*9+['leak','see','see','n']) for v in V}
    return V,R.choice([x for x in V if x!='E']),arms,out,R.choice([1,1,2,9]),R.choice(['local','param'])
def build(c):
    V,start,arms,out,k0,form=c; U=[0]
    def un(x): U[0]+=1; return x.replace('@',str(U[0]))
    T=lambda v:('Own','n','close') if v in 'AB' else ('Oth','m','closeo')
    mk=lambda v,o,src:f'Got::{v}({o})' if T(v)==T(src) else None
    def side(v,a):
        ops,to=a; s=''; S,m,cl=T(v)
        if v in 'CD':
            if ops[0][0]=='see': s+=un('let v@ = o; '+IX)
            return s+({'C':'continue(Got::C(usize(2)), i + usize(1));','D':'continue(Got::D, i + usize(1));','break':'break '+('Got::C(o)' if v=='C' else 'Got::D')+';'}[to])
        s+=un(f'let {S} {{ r: r@, a: l@, d: d@, {m}: n@ }} = o; '); n=U[0]
        for op,k in ops:
            if op=='see': s+=un(SEE(f'r{n}',f'd{n}')+IX)
            elif op=='n': s+=un(f'let v@ = n{n}; '+IX)
            elif op=='write': s+=un(f'loan_read(d{n}) {{ |s@| let q@ = ref_from_ptr(write, r{n}, s@); store(q@!k, usize({k})) }}; ')
            elif op=='write2': s+=un(f'if (c) {{ loan_read(d{n}) {{ |s@| let q@ = ref_from_ptr(write, r{n}, s@); store(q@!k, usize({k})) }} }} else {{ unit }}; ')
            elif op=='stale': s+=un(SEE('pr',f'd{n}'))
        o=f'Own {{ r: r{n}, a: l{n}, d: d{n}, n: n{n} }}'; e=f'Oth {{ r: r{n}, a: l{n}, d: d{n}, m: n{n} }}'
        keep=lambda w:f'Got::{w}({e if w=="E" else o})'; fin=f'close({o}); '
        if to in('A','B','E'): return s+f'continue({keep(to)}, i + usize(1));'
        if to=='break': return s+f'break {keep(v)};'
        if to=='C': return s+fin+'continue(Got::C(usize(1)), i + usize(1));'
        if to=='D': return s+fin+'continue(Got::D, i + usize(1));'
        w='B' if v!='B' else 'A'
        if to=='new': return s+un(f'match try_allocate_one<N>() {{ None => {{ break {keep(v)}; }}, Some(g@) => {{ {fin}continue(Got::{w}(fill(g@, usize(2))), i + usize(1)); }}, }}')
        if to=='leak': return s+un(f'match try_allocate_one<N>() {{ None => {{ break {keep(v)}; }}, Some(g@) => {{ continue(Got::{w}(fill(g@, usize(2))), i + usize(1)); }}, }}')
        return s+fin+f'continue({keep(w)}, i + usize(1));'
    def arm(v):
        a,b=arms[v]; x=side(v,a) if b is None else f'if (c) {{ {side(v,a)} }} else {{ {side(v,b)} }}'
        return v+('' if v=='D' else '(o)')+f' => {{ {x} }},'
    def last(v):
        w=out[v]
        if v=='D': return 'D => { unit },'
        if v=='C': return 'C(o) => { '+(un('let v@ = o; '+IX) if w in('see','n') else '')+'unit },'
        S,m,cl=T(v); s=un(f'let {S} {{ r: r@, a: l@, d: d@, {m}: n@ }} = o; '); n=U[0]
        if w=='see': s+=un(SEE(f'r{n}',f'd{n}')+IX)
        if w=='n': s+=un(f'let v@ = n{n}; '+IX)
        if w!='leak': s+=f'{cl}({S} {{ r: r{n}, a: l{n}, d: d{n}, {m}: n{n} }}); '
        return f'{v}(o) => {{ {s}unit }},'
    D={'A':'A(Own),','B':'B(Own),','C':'C(usize),','D':'D,','E':'E(Oth),'}
    first='Got::'+start+'(a)' if start in 'AB' else '{ close(a); '+('Got::C(usize(3))' if start=='C' else 'Got::D')+' }'
    lp='let h = loop (x = g, i = usize(0)) { if (i < n) { match x { '+' '.join(map(arm,V))+' } } else { break x; } }; match h { '+' '.join(map(last,V))+' }'
    s=P.replace('sum Got { A(Own), B(Own), C(usize), D, E(Oth), }','sum Got { '+' '.join(D[v] for v in V)+' }')
    if form=='param': s+=f'fn run(g: Got, pr: ptr<N>, c: bool, n: usize) -> unit {{ {lp} }}\n'
    s+=f'fn go(c: bool, n: usize) -> unit {{ match try_allocate_one<N>() {{ None => {{ unit }}, Some(g0) => {{ let a0 = fill(g0, usize({k0})); let Own {{ r: pr, a: pa, d: pd, n: pn }} = a0; let a = Own {{ r: pr, a: pa, d: pd, n: pn }}; let g = {first}; '+('run(g, pr, c, n)' if form=='param' else lp)+' }, } }\n'
    s+='fn main() -> unit { '+' '.join(f'go({b}, usize({k}));' for b in('true','false') for k in range(4))+' unit }\n'
    return s.replace('!k','@k')
def truth(c):
    V,start,arms,out,k0,form=c
    for co in(True,False):
        for n in range(6):
          for room in(True,False):
            x=start; k=num=k0
            if x in 'CD': k=3
            for i in range(n):
                a,b=arms[x]; ops,to=a if b is None or co else b; old=i>0 and False
                if x in 'CD':
                    if ops[0][0]=='see' and k>3: return 'index'
                    if to=='break': break
                    k=2 if to=='C' else k; x=to; continue
                for op,w in ops:
                    if op=='see' and k>3 or op=='n' and num>3: return 'index'
                    if op=='write' or op=='write2' and co: k=w
                    if op=='stale' : return 'maybe stale'
                if to=='break': break
                if to in 'ABE': x=to
                elif to in 'CD': x=to; k=1
                elif to=='twice': return 'twice'
                else:
                    if not room: break
                    if to=='leak': return 'leak'
                    x='B' if x!='B' else 'A'; k=num=2
            if out[x]=='leak' and x in 'ABE': return 'leak out'
            if out[x]=='see' and k>3 or out[x]=='n' and (k if x in 'CD' else num)>3 and x!='D': return 'index out'
    return None
def one(a):
    i,c,cs=a; f=f'/tmp/sumloop/{i}.nl'; open(f,'w').write(build(c)); o=[]
    for b in cs:
        p=subprocess.run([b,'--check',f],capture_output=True,text=True); m=re.search(r'\[([A-Z0-9-]+)\]',p.stderr); o.append('ok' if not p.returncode else m.group(1) if m else str(p.returncode))
    t=truth(c); r=''
    if o[-1]=='ok' and (i%3==0 or t):
        x=f'/tmp/sumloop/{i}'
        q=subprocess.run(f'{cs[-1]} --emit-c17-to {x}.c {f} && clang -w -O0 -fsanitize=address,undefined {x}.c -o {x} && {x}; r=$?; rm -f {x} {x}.c; exit $r',shell=True,capture_output=True,text=True)
        r='ran' if not q.returncode else 'RUNFAIL '+q.stderr[:200]
    return i,t,o,r
if __name__=='__main__':
    os.makedirs('/tmp/sumloop',exist_ok=True); seed,n=int(sys.argv[1]),int(sys.argv[2]); cs=sys.argv[3:]; T=collections.Counter(); ex={}
    with ThreadPoolExecutor(4) as E:
        for i,t,o,r in E.map(one,[(i,gen(random.Random(seed+i)),cs) for i in range(n)]):
            for b,x in zip(('old','new') if len(o)>1 else ('new',),o):
                k=(b,t or 'good',x); T[k]+=1; ex.setdefault(k,i)
            if t and o[-1]=='ok': print('FALSE ACCEPT',i,t,o,r)
            if r: T[('run',r[:80])]+=1; ex.setdefault(('run',r[:80]),i)
            if len(o)>1 and o[0]=='ok'!=o[1]: print('LOST',i,o)
    for k in sorted(T): print(k,T[k],ex.get(k,''))
