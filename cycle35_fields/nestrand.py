"""nestrand.py SEED COUNT COMPILER : random loops in loops whose inner loops replace their owner at some entries only.
COMPILER honours NOHINT=1 (no memory of earlier looks).  Both must accept the same programs, with the same C."""
import sys,random,subprocess,os,tempfile,hashlib,collections,concurrent.futures as F,re
sys.path.insert(0,os.path.dirname(__file__)); import deep
TY={'T':('done({v});','match make() {{ Got({m}) => {{ {k} }}, No => {{ {f} }}, }}'),'HeapArray<u8>':('release_heap({v});','match try_heap_array<u8>(usize({n})) {{ None => {{ {f} }}, Some({m}) => {{ {k} }}, }}')}
KHEAD=deep.HEAD.replace('d: LifetimeDomain }','d: LifetimeDomain, k: usize }',1).replace('let T { y, a, d } = o','let T { y, a, d, k } = o').replace('fn make()','fn make(k: usize)').replace('d: d }','d: d, k: k }')
def program(seed):
    R=random.Random(seed)
    if R.random()<.7: return numbered(R)
    ty=R.choice(['T','HeapArray<u8>']); drop,new=TY[ty]; cnt=[0]; fns=[]
    def name(p): cnt[0]+=1; return f'{p}_{cnt[0]}'
    def cond(vs):
        v=R.choice(vs); return R.choice([f'{v} == usize({R.randint(0,2)})',f'{v} < usize({R.randint(1,3)})','flag','n < usize(2)',f'{v} < n'])
    def replace(v,k,vs,f): 
        m=name('m'); return new.format(m=m,n=R.choice([2,3,4]),k=drop.format(v=v)+' '+k(m),f=f)
    def look(v): return f'assert(heap_length(loan_read({v})) >= usize(2)); ' if 0 else ''
    def leaf(v,i,top):
        r=R.random(); up=f'{i} + usize(1)'
        if r<.45: return f'continue({v}, {up});'
        if r<.8: return replace(v,lambda m:f'continue({m}, {up});',None,f'break {v};')
        if r<.9: return f'break {v};'
        return replace(v,lambda m:f'break {m};',None,f'break {v};')
    def body(v,i,vs,d):
        r=R.random()
        if d>0 and r<.6:
            t=name('t'); return f'let {t} = {loop(v,vs,d-1)}; '+tail(t,i,vs,d-1)
        return tail(v,i,vs,d)
    def tail(v,i,vs,d):
        if R.random()<.55: return f'if ({cond(vs)}) {{ {body(v,i,vs,d-1) if d>1 else leaf(v,i,0)} }} else {{ {leaf(v,i,0)} }}'
        return leaf(v,i,0)
    def loop(v,vs,d):
        if R.random()<.3 and len(fns)<3:
            f=name('f'); fns.append(None); k=len(fns)-1
            fns[k]=f'fn {f}(a: {ty}, n: usize, w: usize, flag: bool) -> {ty} {{ {lp("a",["w"],d)} }}\n'
            return f'{f}({v}, n, {R.choice(vs+["usize(0)","usize(1)"])}, {R.choice(["flag","true","false"])})'
        return lp(v,vs,d)
    def lp(v,vs,d):
        o,i=name('o'),name('i')
        return f'loop ({o} = {v}, {i} = {R.choice(["usize(0)","usize(0)",R.choice(vs)])}) {{ if ({i} < n) {{ {body(o,i,vs+[i],d)} }} else {{ break {o}; }} }}'
    b=lp('s',['n'],R.choice([1,2,2,3]))
    main={'T':'match make() { Got(m) => { done(go(m, usize(2), %s)) }, No => { unit }, }','HeapArray<u8>':'match try_heap_array<u8>(usize(2)) { None => { unit }, Some(m) => { release_heap(go(m, usize(2), %s)) }, }'}[ty]%R.choice(['true','false'])
    return deep.HEAD+''.join(reversed(fns))+f'fn go(s: {ty}, n: usize, flag: bool) -> {ty} {{ {b} }}\nfn main() -> unit {{ {main} }}\n'
def numbered(R):
    """Each owner has a number that is used as an index of an array of 3: some are out of range, some only behind a condition."""
    cnt=[0]; fns=[]
    def name(p): cnt[0]+=1; return f'{p}_{cnt[0]}'
    def cond(vs): v=R.choice(vs); return R.choice([f'{v} == usize({R.randint(0,1)})',f'usize(0) < {v}',f'{v} < usize(2)','flag',f'{v} < n'])
    def num(vs,k): return R.choice(['usize(0)','usize(1)','usize(2)','usize(2)',k,k,f'{R.choice(vs)} % usize(3)']+(['usize(3)',f'{k} + usize(1)',R.choice(vs)] if R.random()<.12 else []))
    def leaf(p,i,vs):
        y,a,d,k=p; up=f'{i} + usize(1)'; same=f'T {{ y: {y}, a: {a}, d: {d}, k: {num(vs,k)} }}'; r=R.random(); end=R.choice(['continue','continue','continue','break'])
        out=lambda o: f'continue({o}, {up});' if end=='continue' else f'break {o};'
        if r<.5: return out(same)
        m=name('m'); return f'match make({num(vs,k)}) {{ Got({m}) => {{ done({same}); {out(m)} }}, No => {{ break {same}; }}, }}'
    def body(o,i,vs,d):
        p=[name(x) for x in 'yadk']; s=f'let T {{ y: {p[0]}, a: {p[1]}, d: {p[2]}, k: {p[3]} }} = {o}; '
        if R.random()<.7: s+=f'let {name("z")} = loan_read(h) {{ |r| read(element(array_span(r), {p[3]})) }}; '
        if d>1 and R.random()<.85:
            t=name('t'); inner=loop(f'T {{ y: {p[0]}, a: {p[1]}, d: {p[2]}, k: {num(vs,p[3])} }}',vs,d-1); s+=f'let {t} = {inner}; '
            if R.random()<.3: return s+f'continue({t}, {i} + usize(1));'
            return s+(f'if ({cond(vs)}) {{ continue({t}, {i} + usize(1)); }} else {{ {body(t,i,vs,d-1)} }}' if R.random()<.5 else body(t,i,vs,1))
        if R.random()<.6: return s+f'if ({cond(vs)}) {{ {leaf(p,i,vs)} }} else {{ {leaf(p,i,vs)} }}'
        return s+leaf(p,i,vs)
    def loop(v,vs,d):
        o,i=name('o'),name('i'); return f'loop ({o} = {v}, {i} = {R.choice(["usize(0)","usize(0)",R.choice(vs)])}) {{ if ({i} < n) {{ {body(o,i,vs+[i],d)} }} else {{ break {o}; }} }}'
    b=loop('s',['n'],R.choice([2,3,3]))
    return KHEAD+f'fn go(s: T, h: ref<HeapArray<u8>>, n: usize, flag: bool) -> T {{ {b} }}\n'.replace(', h: ref<HeapArray<u8>>','').replace('{ loop','{ loop',1).replace('-> T { ','-> T { match try_heap_array<u8>(usize(3)) { None => { s }, Some(h) => { let w = ',1)[:-2]+'; release_heap(h); w }, } }\n'+f'fn main() -> unit {{ match make(usize({R.randint(0,2)})) {{ Got(m) => {{ done(go(m, usize(2), {R.choice(["true","false"])})) }}, No => {{ unit }}, }} }}\n'
def run(seed):
    d=tempfile.mkdtemp(); f=d+'/a.nl'; open(f,'w').write(program(seed)); out=[]
    for e in ({},{'NOHINT':'1'}):
        o=d+'/o.c'
        if os.path.exists(o): os.remove(o)
        try: p=subprocess.run([sys.argv[3],'--emit-c17-to',o,f],capture_output=True,text=True,timeout=40,env={**os.environ,**e})
        except subprocess.TimeoutExpired: out.append(('TIME',));continue
        h=open(o).read() if os.path.exists(o) else ''; c=re.sub(r'^loops .*$','',p.stderr,flags=re.M); m=re.search(r'restart (\d+) unexpected (\d+)',p.stderr)
        out.append((p.returncode,c,h,m and m.groups()))
    subprocess.run(['rm','-rf',d]); return seed,out
if __name__=='__main__':
    a=int(sys.argv[1]); tally=collections.Counter()
    with F.ThreadPoolExecutor(4) as ex:
        for s,o in ex.map(run,range(a,a+int(sys.argv[2]))):
            if any(x[0]=='TIME' for x in o): tally['time']+=1; continue
            tally['rc%d'%o[0][0]]+=1; m=re.search(r'\[([A-Z0-9-]+)\]',o[0][1]); tally[m.group(1) if m else 'ok']+=1
            if o[0][3] and int(o[0][3][1]): tally['unexpected used']+=1
            if o[0][3] and o[1][3] and int(o[0][3][0])<int(o[1][3][0]): tally['hint helped']+=1
            if o[0][0]!=o[1][0] or o[0][2]!=o[1][2]: tally['RC']+=1; print('RC',s,o[0][0],o[1][0],o[0][1][:200],o[1][1][:200])
            if o[0][:3]!=o[1][:3]: tally['DIFF']+=1; print('DIFF',s,o[0][0],o[1][0],o[0][1][:150],'|',o[1][1][:150],flush=True)
    print(dict(tally))
