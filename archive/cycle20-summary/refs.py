"""refs.py: random programs in which functions hand each other refs to structs that hold owned arrays (#2596, stage A).
  refs.py COMPILER SEED COUNT [--base COMPILER] [--jobs N] [--big] [--keep DIR] [--env "NAME=V ..."]
  refs.py --write SEED COUNT DIR [--big]      only write the programs and TRUTH.json
Each function reads, writes a field, writes an element, puts back what it read, or exchanges an array for a new one, and calls the
functions before it. A caller tests something (a length, a used count, a divisor, or holds a span), calls, and then uses what it tested.
In one program of four, some uses stand on something that the callee does change (`stale`). The answer does not come from any compiler:
 - `may`: for each function and ref parameter, the fields that some operation in it (or in what it calls) writes or exchanges, from the text
 - `seen`: the same from runs by an interpreter that is written from the specification and that notes every write, also of an equal value
A program that breaks a condition in a run, of `go` or of one function alone in a random state, and is accepted is a FALSE
ACCEPTANCE. A program without a `stale` use must be accepted. `seen` is always inside `may` (checked here)."""
import sys,random,re,subprocess,tempfile,pathlib,collections,json,os,time
from concurrent.futures import ProcessPoolExecutor
HERE=pathlib.Path(__file__).resolve().parent; sys.path.append(str(HERE.parent/'cycle19-scale')); import pank
# ---- the interpreter, with a note of every write
LOG=[]
class Cell:
    __slots__=('x',)
    def __init__(s,v): s.x=v
    @property
    def v(s): return s.x
    @v.setter
    def v(s,n): LOG.append(s); s.x=n
pank.Cell=Cell
def places(v,path,o):
    """cell -> path: a field, `[]` for the elements of an array, the field of an array itself for its exchange"""
    if isinstance(v,pank.Rec):
        for k,c in v.f.items(): o[id(c)]=(path+'.'+k).strip('.'); places(c.x,(path+'.'+k).strip('.'),o)
    elif isinstance(v,pank.Heap):
        for c in v.c: o[id(c)]=path+'[]'; places(c.x,path+'[]',o)
class Watch(pank.Program):
    def __init__(s,t): super().__init__(t); s.seen=collections.defaultdict(set); s.limit=200000
    def ev(s,e,env):
        if s.steps>s.limit: raise Long
        return super().ev(e,env)
    def run(s,l,name,args):
        ps=s.p.fns[name][0]; M=[]
        for (n,t),a in zip(ps,args):
            if isinstance(a,pank.Ref) and a.m=='write': o={id(a.c):''}; places(a.c.x,'',o); M.append((n,o))
            elif isinstance(a,pank.Span) and a.m=='write': o={id(c):'[]' for c in a.c[a.o:a.o+a.n]}; M.append((n,o))
        at=len(LOG)
        try: return super().run(l,name,args)
        finally:
            if M:
                ids={id(c) for c in LOG[at:]}
                for n,o in M:
                    for i in ids&o.keys(): s.seen[name,n].add(o[i])
class Long(Exception): pass
# ---- the programs
HEAD='''struct Buf { data: HeapArray<u8>, used: usize, marks: usize }
struct Row { key: u8, count: usize }
struct Desk { left: Buf, right: Buf, rows: HeapArray<Row>, held: usize, moves: usize }'''
ARR={'B':[('b','data','u8')],'D':[('d@left','left.data','u8'),('d@right','right.data','u8'),('d@rows','rows','Row')]}
class G:
    def __init__(s,r,big=False): s.r=r; s.k=0; s.F=[]; s.big=big; s.wrong=r.choice((0,0,0,.05 if big else .3)); s.tag=collections.Counter()
    def new(s,p): s.k+=1; return f'{p}{s.k}'
    # a function: name, params [(name,kind)], result 'usize'|'bool'|'unit', may {param: set of paths}
    def leaf(s,i):
        r=s.r; n=f'f{i}'; k=r.choice(['size','get','put','put','reset','back','same','fill','touch','turn','fresh','fresh','maybe','row','addrow','bump','lead','min','count'])
        W={}
        if k=='size': p='b: ref<read,Buf>'; P=[('b','rB')]; R='usize'; t=f'read(b@{r.choice(["used","marks"])})'
        elif k=='get': P=[('b','rB'),('i','n')]; p='b: ref<read,Buf>, i: usize'; R='usize'; t='let z = array_span(b@data);\n    if (i < len(z)) { usize(read(element(z, i))) } else { usize(0) }'
        elif k=='put': P=[('b','B'),('v','n')]; p='b: ref<write,Buf>, v: usize'; R='bool'; W={'b':{'used','data[]'}}; t='let u = read(b@used);\n    let z = array_span(b@data);\n    if (u < len(z)) { store(element(z, u), u8(v % usize(200))); store(b@used, u + usize(1)); true } else { false }'
        elif k=='reset': f=r.choice(['used','marks']); P=[('b','B')]; p='b: ref<write,Buf>'; R='unit'; W={'b':{f}}; t=f'store(b@{f}, usize({r.choice((0,0,1,7))}));'
        elif k=='back': f=r.choice(['used','marks']); P=[('b','B')]; p='b: ref<write,Buf>'; R='usize'; W={'b':{f}}; t=f'let u = read(b@{f});\n    store(b@{f}, usize(0));\n    let g = len(array_span(b@data));\n    store(b@{f}, u);\n    g'
        elif k=='same': P=[('b','B')]; p='b: ref<write,Buf>'; R='unit'; W={'b':{'data[]'}}; t='let z = array_span(b@data);\n    loop (i = usize(0)) {\n        if (i >= len(z)) { break unit; } else { unit };\n        store(element(z, i), read(element(z, i)));\n        continue(i + usize(1));\n    }'
        elif k=='fill': P=[('s','S'),('v','n')]; p='s: span<write,u8>, v: usize'; R='usize'; W={'s':{'[]'}}; t='let c = u8(v % usize(100));\n    loop (i = usize(0)) {\n        if (i >= len(s)) { break unit; } else { unit };\n        store(element(s, i), c);\n        continue(i + usize(1));\n    };\n    len(s)'
        elif k=='touch': P=[('m','M')]; p='m: ref<write,usize>'; R='unit'; W={'m':{''}}; t='let v = read(m);\n    if (v < usize(50)) { store(m, v + usize(1)); } else { store(m, usize(1)); };'
        elif k in('fresh','maybe'):
            P=[('b','B'),('a','n')]; p='b: ref<write,Buf>, a: usize'; R='bool'; W={'b':{'data'}}; z=r.choice([1,1,2,6]); clear=r.random()<.6
            if clear: W['b']|={'used'}
            t=(f'if (a < usize({r.choice((1,2,4))})) {{ return false; }} else {{ unit }};\n    ' if k=='maybe' else '')+f'match try_heap_array<u8>(usize({z})) {{\n        None => {{ false }},\n        Some(n) => {{ let o = replace(b@data, n); release_heap(o); {"store(b@used, usize(0)); " if clear else ""}true }},\n    }}'
        elif k=='turn': P=[('a','B'),('b','B')]; p='a: ref<write,Buf>, b: ref<write,Buf>'; R='bool'; W={'a':{'data'},'b':{'data'}}; t=f'match try_heap_array<u8>(usize({r.choice((1,3))})) {{\n        None => {{ false }},\n        Some(n) => {{ let x = replace(a@data, n); let y = replace(b@data, x); release_heap(y); true }},\n    }}'
        elif k=='row': P=[('d','rD'),('i','n')]; p='d: ref<read,Desk>, i: usize'; R='usize'; t='let z = array_span(d@rows);\n    if (i >= len(z)) { return usize(0); } else { unit };\n    let e = element(z, i);\n    read(e@count)'
        elif k=='addrow': P=[('d','D'),('v','n')]; p='d: ref<write,Desk>, v: usize'; R='bool'; W={'d':{'held','rows[].key','rows[].count'}}; t='let h = read(d@held);\n    let z = array_span(d@rows);\n    if (h >= len(z)) { return false; } else { unit };\n    store(element(z, h), Row { key: u8(v % usize(9)), count: usize(1) });\n    store(d@held, h + usize(1));\n    true'
        elif k=='bump': P=[('d','D'),('i','n')]; p='d: ref<write,Desk>, i: usize'; R='unit'; W={'d':{'rows[].count'}}; t='let z = array_span(d@rows);\n    if (i >= len(z)) { return unit; } else { unit };\n    let e = element(z, i);\n    let c = read(e@count);\n    if (c < usize(90)) { store(e@count, c + usize(1)); } else { unit };'
        elif k=='lead': P=[('d','D')]; p='d: ref<write,Desk>'; R='unit'; f=r.choice(['moves','held']); W={'d':{f}}; t=f'store(d@{f}, {"read(d@held) / usize(2)" if f=="moves" else "usize(0)"});'
        elif k=='min': P=[('x','n'),('y','n')]; p='x: usize, y: usize'; R='usize'; t='if (x < y) { x } else { y }'
        else: P=[('s','rS'),('v','n')]; p='s: span<read,u8>, v: usize'; R='usize'; t='loop (i = usize(0), c = usize(0)) {\n        if (i >= len(s)) { break c; } else { unit };\n        if (usize(read(element(s, i))) == v && c < usize(9000)) { continue(i + usize(1), c + usize(1)); } else { continue(i + usize(1), c); }\n    }'
        s.tag[k]+=1; s.F.append((n,P,R,W)); return f'fn {n}({p}) -> {R} {{\n    {t}\n}}'
    def vals(s,V): return s.r.choice(V) if s.r.random()<.75 else f'usize({s.r.choice((0,1,2,3,5))})'
    def callable(s,own):
        """a call of an earlier function with the refs in reach; own: [(expression, path from the parameter, kind)]. -> text, result name, result type, writes {(param,path)}"""
        r=s.r
        for _ in range(12):
            n,P,R,W=r.choice(s.F); A=[]; w=set(); used=set(); ok=True
            for q,k in P:
                if k=='n': A.append(None); continue
                c=[x for x in own if x[2]==(k[1:] if k[0]=='r' else k) and not any(x[0]==u or x[1]==y[1] or x[1][1].startswith(y[1][1]+'.') and x[1][0]==y[1][0] or y[1][1].startswith(x[1][1]+'.') and x[1][0]==y[1][0] or '' in(x[1][1],y[1][1]) and x[1][0]==y[1][0] for u,y in used)]
                if not c: ok=False; break
                x=r.choice(c); used.add((x[0],x)); A.append(x[0])
                for z in W.get(q,()): w.add((x[1][0],(x[1][1]+('' if z.startswith('[]') or not z or not x[1][1] else '.')+z)))
            if ok: return n,A,R,w
        return None
    def call(s,own,V,o):
        c=s.callable(own)
        if not c: return set()
        n,A,R,w=c; y=s.new('r'); s.tag['call']+=1
        t=f'{n}({", ".join(a or s.vals(V) for a in A)})'
        o.append(f'let {y} = {t};' if R!='unit' else f'{t};')
        if R=='usize': V.append(y)
        return w
    def upper(s,i,last=False):
        r=s.r; n=f'f{i}'; shape='D' if last else r.choice(['B','B','D','D','BB'])
        P={'B':[('b','B'),('a','n')],'D':[('d','D'),('a','n')],'BB':[('b','B'),('c','B'),('a','n')]}[shape]
        T={'B':'ref<write,Buf>','D':'ref<write,Desk>','n':'usize'}; o=[]; V=['a']; W=collections.defaultdict(set)
        own=[]; buf=[]
        def addbuf(x,p,q):
            own.append((x,(p,q),'B')); buf.append((x,p,q)); j=(q+'.' if q else '')
            own.append((x+'@marks',(p,j+'marks'),'M')); own.append((x+'@used',(p,j+'used'),'M')); own.append((f'array_span({x}@data)',(p,j+'data'),'S'))
        for q,k in P:
            if k=='B': addbuf(q,q,'')
            if k=='D':
                own.append((q,(q,''),'D')); o+=[f'let l = {q}@left;',f'let g = {q}@right;']; addbuf('l',q,'left'); addbuf('g',q,'right')
                own.append((q+'@moves',(q,'moves'),'M'))
        def note(w):
            for p,q in w: W[p].add(q)
        def use():
            """a test, one or two calls, a use of what was tested"""
            x,p,q=r.choice(buf); j=(q+'.' if q else ''); h=r.choice(['len','held','field','div','rows' if shape=='D' else 'len','slot']); bad=r.random()<s.wrong; s.tag['use '+h]+=1
            need={'len':{j+'data'},'held':{j+'data'},'field':{j+'data',j+'used'},'div':{j+'marks'},'slot':{j+'data',j+'used'},'rows':{'rows','held'}}[h]; pp=p if h!='rows' else 'd'
            for _ in range(30):
                oo=[]; VV=list(V); w=set()
                # a held span may not go to a function as a second ref to the same array only when it is exchanged: that is the compiler's to say
                for _ in range(r.choice((1,1,2,3))): w|=s.call(own,VV,oo)
                hit=any(a==pp and b in need for a,b in w)
                if hit==bad and oo: break
            else: return
            s.tag['stale']+=hit; note(w); m=s.new('n'); z=s.new('z'); I=lambda L:''.join('\n        '+t for t in L)
            keep=r.random()<.3
            if h=='len': i=s.vals(V); o.append(f'let {m} = {i};'); o.append(f'if ({m} < len(array_span({x}@data))) {{{I(oo)}\n        store(element(array_span({x}@data), {m}), u8({r.randint(0,9)}));\n    }} else {{ unit }};'); W[p].add(j+'data[]')
            elif h=='held': i=s.vals(V); o.append(f'{{\n        let {z} = array_span({x}@data);\n        if ({i} < len({z})) {{{I(oo)}\n        store(element({z}, {i}), u8({r.randint(0,9)}));\n        }} else {{ unit }};\n    }};'); W[p].add(j+'data[]')
            elif h=='field': o.append(f'if (read({x}@used) < len(array_span({x}@data))) {{{I(oo)}\n        store(element(array_span({x}@data), read({x}@used)), u8({r.randint(0,9)}));\n    }} else {{ unit }};'); W[p].add(j+'data[]')
            elif h=='slot': o.append(f'let {m} = read({x}@used);'); o.append(f'if ({m} < len(array_span({x}@data)) && {m} > usize(0)) {{{I(oo)}\n        store({x}@marks, usize(read(element(array_span({x}@data), read({x}@used) - usize(1)))));\n    }} else {{ unit }};'); W[p].add(j+'marks')
            elif h=='div': v=s.new('q'); o.append(f'let {v} = if (read({x}@marks) != usize(0)) {{{I(oo)}\n        {s.vals(V)} {r.choice("/%")} read({x}@marks)\n    }} else {{ usize(0) }};'); V.append(v)
            else: o.append(f'if (read(d@held) < len(array_span(d@rows))) {{{I(oo)}\n        let e = element(array_span(d@rows), read(d@held));\n        store(e@key, u8({r.randint(0,9)}));\n    }} else {{ unit }};'); W['d'].add('rows[].key')
        for _ in range(r.choice((1,2,2,3)) if not s.big else r.choice((2,3,4,5))):
            if r.random()<.72: use()
            else: note(s.call(own,V,o))
        s.F.append((n,P,'usize',{k:set(v) for k,v in W.items()})); end=s.vals(V)
        return f'fn {n}({", ".join(f"{q}: {T[k]}" for q,k in P)}) -> usize {{\n    '+'\n    '.join(o)+f'\n    {end}\n}}'
    def program(s):
        r=s.r; a,b=(r.randint(4,7),r.randint(2,4)) if not s.big else (r.randint(10,16),r.randint(8,14)); T=[HEAD]; i=0
        for _ in range(a): T.append(s.leaf(i)); i+=1
        for j in range(b): T.append(s.upper(i,j==b-1)); i+=1
        top=f'f{i-1}'; x,y,z=[r.choice((1,2,3,5)) for _ in range(3)]; m=r.choice((1,2)); c=' '.join(f'let v{k} = {top}(w, {"a" if not k else "v0 / usize(2)"});' for k in range(m))
        T.append(f'''export(c) fn go(a: usize) -> usize {{
    match try_heap_array<u8>(usize({x})) {{ None => {{ usize(0) }}, Some(p) => {{
    match try_heap_array<u8>(usize({y})) {{ None => {{ release_heap(p); usize(0) }}, Some(q) => {{
    match try_heap_array<Row>(usize({z})) {{ None => {{ release_heap(p); release_heap(q); usize(0) }}, Some(rows) => {{
        let k = Desk {{ left: Buf {{ data: p, used: usize({r.randint(0,2)}), marks: usize({r.randint(0,1)}) }}, right: Buf {{ data: q, used: usize({r.randint(0,2)}), marks: usize(3) }}, rows: rows, held: usize({r.randint(0,1)}), moves: usize(0) }};
        let v = loan_write(k) {{ |w| {c} v{m-1} }};
        let Desk {{ left, right, rows: t, held, moves }} = k;
        let Buf {{ data: d1, used: u1, marks: m1 }} = left;
        let Buf {{ data: d2, used: u2, marks: m2 }} = right;
        release_heap(d1); release_heap(d2); release_heap(t);
        v
    }}, }} }}, }} }}, }}
}}''')
        may={f'{n}/{p}':sorted(q) for n,P,_,W in s.F for p,k in P if k in('B','D','M','S') for q in [W.get(p,set())]}
        return '\n'.join(T)+'\n',may
IN=[0,1,2,3,4,5,6,9,150,2**64-1]
def oracle(t,probe=12):
    """runs go, then each function alone in random states: a definition must be right for every argument"""
    pr=Watch(t); res=[]; bad=None; r=random.Random(5)
    for a in IN:
        LOG.clear(); pr.steps=0
        try: res.append((a,pr.call('go',[('usize',a)])[1]))
        except Long: res.append((a,None))
        except pank.Trap as e: bad=bad or ('go',a,str(e))
    num=lambda top=9: ('usize',r.choice((0,0,1,1,2,3,5,r.randint(0,top))))
    def heap(row=False):
        n=r.choice((0,1,2,3,6)); return pank.Heap('Row' if row else 'u8',[Cell(pank.Rec('Row',{'key':Cell(('u8',r.randint(0,9))),'count':Cell(num())}) if row else ('u8',r.randint(0,9))) for _ in range(n)])
    buf=lambda: pank.Rec('Buf',{'data':Cell(heap()),'used':Cell(num()),'marks':Cell(num(60))})
    def arg(ty):
        m='write' if '<write' in ty else 'read'
        if ty=='usize': return num(300)
        if ty.startswith('span'): h=heap(); return pank.Span(m,'u8',h.c,0,len(h.c),h)
        if 'Buf' in ty: return pank.Ref(m,Cell(buf()))
        if 'Desk' in ty: return pank.Ref(m,Cell(pank.Rec('Desk',{'left':Cell(buf()),'right':Cell(buf()),'rows':Cell(heap(True)),'held':Cell(num()),'moves':Cell(num())})))
        return pank.Ref(m,Cell(num(60)))
    for n,(ps,_,_,ex) in pr.p.fns.items():
        if ex: continue
        for _ in range(probe):
            LOG.clear(); pr.steps=0; pr.heaps=[]
            try: pr.run(0,n,[arg(ty) for _,ty in ps])
            except Long: pass
            except pank.Trap as e: bad=bad or (n,None,str(e))
    return ('undefined',bad) if bad else ('fine',res),{f'{n}/{p}':sorted(v) for (n,p),v in pr.seen.items()}
def make(seed,big): r=random.Random(seed); g=G(r,big); t,may=g.program(); return t,may,g.tag
def ck(c,p,env=None):
    b=time.time()
    try: q=subprocess.run([c,'--check',p],capture_output=True,text=True,timeout=120,env=dict(os.environ,**(env or {})))
    except subprocess.TimeoutExpired: return 'TIMEOUT',120,''
    m=re.search(r'error\(\w+\)\[([A-Z0-9-]+)\]',q.stderr); return ('ok' if not q.returncode else m[1] if m and q.returncode==3 else f'crash {q.returncode}'),time.time()-b,q.stderr
def inside(seen,may):
    for k,v in seen.items():
        for x in v:
            if x.endswith('[]') and x[:-2] in may.get(k,()): continue      # the elements left with the array that was exchanged
            if x not in may.get(k,()) and not (x+'.key' in may.get(k,()) or x in('rows[]',) ): return k,x
def one(j):
    comp,base,env,seed,big=j; t,may,tag=make(seed,big); (o,why),seen=oracle(t); d=pathlib.Path(tempfile.mkdtemp()); p=d/'x.nl'; p.write_text(t)
    a,s,_=ck(comp,str(p),env); b=ck(base,str(p))[0] if base else None; n=None
    if a=='ok':
        q=subprocess.run([comp,'--emit-c-library',str(d/'x'),str(p)],capture_output=True,text=True,env=dict(os.environ,**(env or {})))
        if q.returncode: n='no C '+q.stderr[:200]
        elif o=='fine':
            rows=[x for x in why if x[1] is not None]; (d/'m.c').write_text('#include "x.h"\n#include <stdio.h>\nint main(void){'+''.join(f'printf("%zu\\n",(size_t)go({x}ULL));' for x,_ in rows)+'return 0;}')
            c=subprocess.run(['cc','-std=gnu17','-w','-O1','-fsanitize=address,undefined','-fno-sanitize-recover=all','-I',str(d),str(d/'m.c'),str(d/'x.c'),'-o',str(d/'m')],capture_output=True,text=True)
            if c.returncode: n='cc '+c.stderr[:300]
            else: q=subprocess.run([str(d/'m')],capture_output=True,text=True); n='right' if not q.returncode and q.stdout.split()==[str(v) for _,v in rows] else f'WRONG {q.returncode} {q.stderr[:200]}'
    subprocess.run(['rm','-rf',str(d)]); return seed,a,b,o,why if o!='fine' else None,n,s,dict(tag),inside(seen,may),t
def main():
    v=sys.argv[1:]; opt={}
    for k in('--base','--jobs','--keep','--env'):
        if k in v: i=v.index(k); opt[k]=v[i+1]; del v[i:i+2]
    big='--big' in v; v=[x for x in v if x not in('--big','--odd')]
    if v[0]=='--write':
        d=pathlib.Path(v[3]); d.mkdir(parents=True,exist_ok=True); T={}
        for i in range(int(v[2])):
            s=int(v[1])*1000000+i; t,may,_=make(s,big); (o,why),seen=oracle(t); (d/f'{s}.nl').write_text(t); T[s]=dict(run=o,why=why if o!='fine' else None,may=may,seen=seen)
        (d/'TRUTH.json').write_text(json.dumps(T,indent=0)); print(len(T),collections.Counter(x['run'] for x in T.values())); return
    env=dict(x.split('=',1) for x in opt.get('--env','').split()); C=collections.Counter(); W=collections.Counter(); tags=collections.Counter(); secs=0; top=0; lines=0; base=opt.get('--base'); keep=opt.get('--keep') and pathlib.Path(opt['--keep'])
    if keep: keep.mkdir(parents=True,exist_ok=True)
    with ProcessPoolExecutor(int(opt.get('--jobs',4))) as ex:
        for s,a,b,o,why,n,sec,tag,ins,t in ex.map(one,[(v[0],base,env,int(v[1])*1000000+i,big) for i in range(int(v[2]))],chunksize=4):
            C['programs']+=1; C[o]+=1; C['accepted']+=a=='ok'; secs+=sec; top=max(top,sec); lines+=t.count('\n'); tags.update(tag); k=None
            if o=='fine' and a!='ok': W[a+(' stale' if tag.get('stale') else '')]+=1; k='no-stale' if not tag.get('stale') and '--odd' in sys.argv else None
            if ins: print('NOT IN MAY',s,ins); k='may'
            if a.startswith(('crash','TIME')): print('ODD',s,a); k='odd'
            if a=='ok' and o=='undefined': C['FALSE']+=1; print('FALSE ACCEPTANCE',s,why); k='false'
            if a=='ok' and o=='fine':
                C['fine and accepted']+=1; C['native right']+=n=='right'
                if n!='right': print('NATIVE',s,n); k='native'
            if b=='ok' and a!='ok': C['LOST']+=1; print('LOST',s,a); k='lost'
            if b and b!='ok' and a=='ok': C['new']+=1
            if k and keep: (keep/f'{k}-{s}.nl').write_text(t)
    print(dict(C),f'{lines/C["programs"]:.0f} lines each, check {secs:.0f} s in all, slowest {top:.1f} s'); print('fine but refused',W.most_common(8)); print(dict(tags))
if __name__=='__main__': main()
