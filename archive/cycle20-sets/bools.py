"""bools.py: a condition kept in a `bool`, beside the same condition written in the `if` (#2590, #2598, cycle 20).
  bools.py COMPILER SEED COUNT [--base COMPILER] [--jobs N] [--keep DIR]
  bools.py --write SEED COUNT DIR             only write the programs and TRUTH.json
Each case is written in up to three forms:
 direct  the condition stands in the `if` that guards the use
 named   it is kept with `let v = ...;` (and combined with !, &&, ||, an if expression, or a function result) and used later
 stale   as `named`, but the index, the target or the length changes between the test and the use
The truth comes from runs by the interpreter of cycle19-scale/pank.py over all small and some extreme arguments, never from a compiler: a
run that breaks a condition is certain, and an accepted program with such a run is a FALSE ACCEPTANCE. `fine` means that no run broke.
A stale form can be fine by chance; only the runs decide."""
import sys,random,subprocess,tempfile,pathlib,collections,json,re,time,itertools
from concurrent.futures import ProcessPoolExecutor
HERE=pathlib.Path(__file__).resolve().parent; sys.path.append(str(HERE.parent/'cycle19-scale')); import pank
C=pank.Cell; TOP=2**64-1
ind=lambda t,k=1: '\n'.join('    '*k+l if l else l for l in t.split('\n'))
class G:
    def __init__(s,r): s.r=r; s.k=0; s.fns=[]
    def new(s,p='v'): s.k+=1; return f'{p}{s.k}'
    def spell(s,a,op,b):
        """a op b, sometimes turned round or negated"""
        q=s.r.random(); turn={'<':'>','<=':'>=','>':'<','>=':'<=','==':'==','!=':'!='}; no={'<':'>=','<=':'>','>':'<=','>=':'<','==':'!=','!=':'=='}
        if q<.6: return f'{a} {op} {b}'
        if q<.8: return f'{b} {turn[op]} {a}'
        return f'!{{ {a} {no[op]} {b} }}'
    def name(s,parts,order=False):
        """statements that keep the conjunction of parts in bools, and the text of the guard"""
        r=s.r; out=[]; P=[]
        if order and len(parts)>1:             # the second part has a value only where the first holds
            a,b=parts; v=s.new()
            if r.random()<.5: out.append(f'let {v} = {a} && {b};')
            else: w=s.new(); out+=[f'let {w} = {a};',f'let {v} = if ({w}) {{ {b} }} else {{ false }};']
            return out,v
        for p in parts:
            q=r.random()
            if q<.7: v=s.new(); out.append(f'let {v} = {p};'); P.append(v)
            elif q<.85: v=s.new(); out.append(f'let {v} = !{{ {p} }};'); P.append('!'+v)
            else: P.append(p)
        if not out: v=s.new(); out.append(f'let {v} = {P[0]};'); P[0]=v
        while len(P)>1:
            a,b=P.pop(0),P.pop(0); q=r.random(); v=s.new()
            if q<.35: P.insert(0,f'{a} && {b}'); 
            elif q<.6: out.append(f'let {v} = {a} && {b};'); P.insert(0,v)
            elif q<.85: out.append(f'let {v} = if ({a}) {{ {b} }} else {{ false }};'); P.insert(0,v)
            else:
                f=lambda x: x[1:] if re.fullmatch(r'!\w+',x) else '!{ '+x+' }' if not re.fullmatch(r'\w+',x) else '!'+x
                out.append(f'let {v} = {f(a)} || {f(b)};'); P.insert(0,'!'+v)
        g=P[0]
        if r.random()<.2: v=s.new(); out.append(f'let {v} = {g};'); g=v
        return out,g
    def guard(s,g,use,other):
        """the use under the guard, in one of the usual shapes"""
        q=s.r.random()
        if q<.45: return f'if ({g}) {{\n{ind(use)}\n}} else {{ {other} }}'
        neg=g[1:] if re.fullmatch(r'!\w+',g) else '!'+g if re.fullmatch(r'\w+',g) else '!{ '+g+' }'
        if q<.75: return f'if ({neg}) {{ return {other}; }} else {{ unit }};\n{use}'
        return f'if ({neg}) {{ {other} }} else {{\n{ind(use)}\n}}'
# each family: -> parameters, result type, before, parts, the use, the other value, the changes (statement that makes the test stale)
def element(g):
    r=g.r; w=r.random()<.3; q=[('s',f'span<{"write" if w else "read"},u8>'),('t','span<read,u8>'),('i','usize'),('j','usize')]
    parts=[g.spell('i','<','len(s)')]+[g.spell(*r.choice([('j','<','len(t)'),('i','!=','j'),('j','>','usize(0)')])) for _ in range(r.choice((0,1,1)))]; r.shuffle(parts)
    use=f'read(element(s, i))' if not w else 'store(element(s, i), u8(1));\nu8(2)'
    bad=r.choice([use.replace('s, i','t, i'),use.replace('s, i','s, j'),'let m = i / usize(2) + usize(1);\n'+use.replace('s, i','s, m'),'let m = len(s) - i;\n'+use.replace('s, i','s, m')]) if not w else use.replace('s, i','s, j')
    return q,'u8',[],parts,use,'u8(0)',[('use',bad)]
def window(g):
    r=g.r; q=[('s','span<read,u8>'),('a','usize'),('n','usize')]
    use='let z = subspan(s, a, n);\nlen(z)'; parts=[g.spell('a','<=','len(s)'),'n <= len(s) - a']
    v=r.choice(['let z = subspan(s, n, a);\nlen(z)','let z = subspan(s, a, n + usize(1));\nlen(z)','let m = a + usize(1);\nlet z = subspan(s, m, n);\nlen(z)'])
    return q,'usize',[],parts,use,'usize(0)',[('use',v)]
def arith(g):
    r=g.r; T=r.choice(['usize','u8','i8','u32','i32','i64']); lo,hi=pank.RANGE[T] if hasattr(pank,'RANGE') else {'usize':(0,TOP),'u8':(0,255),'i8':(-128,127),'u32':(0,2**32-1),'i32':(-2**31,2**31-1),'i64':(-2**63,2**63-1)}[T]
    q=[('x',T),('y',T)]; k=r.choice(['sub','add','div','inc','dec'])
    if k=='sub': parts=[g.spell('y','<=','x')]+([g.spell('y','>=',f'{T}(0)')]*(lo<0)); use='x - y'; bad='y - x'
    elif k=='add': parts=[g.spell('x','<=',f'{T}({hi}) - y')]+([g.spell('y','>=',f'{T}(0)')] if lo<0 else []); use='x + y'; bad=r.choice([f'x + y + {T}(1)','x + x'])
    elif k=='div': parts=[g.spell('y','!=',f'{T}(0)')]+([g.spell('y','!=',f'{T}(-1)')] if lo<0 else []); use='x / y'; bad=r.choice(['y / x','let m = y / '+T+'(2);\nx / m'])
    elif k=='inc': parts=[g.spell('x','<','y')]; use=f'x + {T}(1)'; bad=r.choice([f'y + {T}(1)',f'x + {T}(2)'])
    else: parts=[g.spell('x','>','y')]; use=f'x - {T}(1)'; bad=f'y - {T}(1)'
    if len(parts)>1 and k in('add','sub') and lo<0: parts=[parts[1],parts[0]]
    return q,T,[],parts,use,f'{T}(0)',[('use',bad)]
def field(g):
    r=g.r; q=[('s','span<read,u8>'),('p','ref<write,Pos>'),('k','usize')]
    parts=[g.spell('read(p@at)','<','len(s)')]+([g.spell('read(p@at)','<','read(p@end)')] if r.random()<.5 else [])
    use=r.choice(['read(element(s, read(p@at)))','let c = read(element(s, read(p@at)));\nstore(p@at, read(p@at) + usize(1));\nc'])
    good=r.choice([None,'store(p@end, k);','store(p@seen, k);']) if len(parts)==1 else r.choice([None,'store(p@seen, k);'])
    return q,'u8',[],parts,use,'u8(0)',[('between',r.choice(['store(p@at, k);','store(p@at, read(p@end));','move_on(p);']))],good
def array(g):
    r=g.r; q=[('h','ref<write,Bag>'),('i','usize')]; parts=[g.spell('i','<','len(array_span(h@data))')]+([g.spell('i','<','read(h@used)')] if r.random()<.4 else [])
    use=r.choice(['read(element(array_span(h@data), i))','store(element(array_span(h@data), i), u8(3));\nu8(1)'])
    return q,'u8',[],parts,use,'u8(0)',[('between',r.choice(['renew(h);','match try_heap_array<u8>(usize(1)) {\n    None => { return u8(9); },\n    Some(n) => { release_heap(replace(h@data, n)); },\n};']))],r.choice([None,'store(h@used, i);','touch(h);'])
def loops(g):
    """the bool travels as a loop value"""
    r=g.r; q=[('s','span<read,u8>'),('n','usize')]; acc='c'
    def text(form,step,first):
        if form=='direct': return 'loop (i = usize(0), c = usize(0)) {\n    if (i < len(s)) {\n        if (read(element(s, i)) == u8(0)) { continue(i + usize(1), c); } else { continue(i + usize(1), c + usize(1)); }\n    } else { break c; }\n}'
        if form=='inner': return f'loop (i = usize(0), c = usize(0)) {{\n    let more = {g.spell("i","<",step)};\n    if (!more) {{ break c; }} else {{ unit }};\n    let one = read(element(s, i)) != u8(0);\n    continue(i + usize(1), if (one) {{ c + usize(1) }} else {{ c }});\n}}'
        return f'loop (i = usize(0), more = {first}, c = usize(0)) {{\n    if (more) {{\n        let d = if (read(element(s, i)) == u8(0)) {{ c }} else {{ c + usize(1) }};\n        let m = i + usize(1);\n        continue(m, {step}, d);\n    }} else {{ break c; }}\n}}'
    f='usize(0) < len(s)'
    if r.random()<.5: return q,'usize',{'direct':text('direct',0,0),'named':text('inner','len(s)',0),'stale':text('inner',r.choice(['n','len(s) + usize(1)' if r.random()<.3 else 'n']),0)}
    a,b=r.choice([('m < len(s)','true'),('i < len(s)',f),('m <= len(s)',f),('m < n',f),('more',f)]); return q,'usize',{'direct':text('direct',0,0),'named':text('carry',g.spell('m','<','len(s)'),f),'stale':text('carry',a,b)}
def merge(g):
    r=g.r; q=[('a','span<read,u8>'),('b','span<read,u8>'),('w','span<write,u8>')]
    ga,gb=r.choice([('x','y'),('l','k')]); less=r.choice(['read(element(a, {0})) <= read(element(b, {1}))','!{{ read(element(b, {1})) < read(element(a, {0})) }}']).format(ga,gb)
    H=f'loop ({ga} = usize(0), {gb} = usize(0)) {{\n    '; B=f'let at = {ga} + {gb};\n        if (at >= len(w)) {{ break at; }} else {{ unit }};\n        '
    H+=f'assert({ga} <= len(a) && {gb} <= len(b));\n    '
    L=f'store(element(w, at), read(element(a, {ga})));\n            continue({ga} + usize(1), {gb});'; R=f'store(element(w, at), read(element(b, {gb})));\n            continue({ga}, {gb} + usize(1));'
    d=H+f'if ({ga} >= len(a) && {gb} >= len(b)) {{ break {ga} + {gb}; }} else {{\n        {B}if ({gb} >= len(b)) {{\n            {L}\n        }} else {{\n            if ({ga} < len(a)) {{\n                if ({less}) {{ {L} }} else {{ {R} }}\n            }} else {{ {R} }}\n        }}\n    }}\n}}'
    def named(la,lb,stop,pick,other): return H+f'let more_a = {la};\n    let more_b = {lb};\n    if ({stop}) {{ break {ga} + {gb}; }} else {{\n        let left = if ({pick}) {{ {less} }} else {{ {other} }};\n        {B}if (left) {{\n            {L}\n        }} else {{\n            {R}\n        }}\n    }}\n}}'
    A=(g.spell(ga,'<','len(a)'),g.spell(gb,'<','len(b)'),r.choice(['!more_a && !more_b','!{ more_a || more_b }']),'more_a && more_b',r.choice(['more_a','!more_b'])); Z=list(A)
    i,x=r.choice([(0,f'{ga} <= len(a)'),(1,f'{gb} < len(a)'),(2,'!more_a || more_b' ),(2,'!more_a && more_b'),(3,'more_a || more_b'),(4,'more_b'),(4,'true')]); Z[i]=x
    return q,'usize',{'direct':d,'named':named(*A),'stale':named(*Z)}
def product(g):
    """the bound of a product reaches a sum"""
    r=g.r; T=r.choice([('i8','i32'),('u8','u32'),('i16','i64'),('i16','i32'),('u8','i32'),('i8','i64')]); lo,hi={'i8':(-128,127),'u8':(0,255),'i16':(-32768,32767)}[T[0]]; HI=2**(63 if T[1]=='i64' else 31 if T[1]=='i32' else 32)-1
    k=r.choice(['square','two','gap']); q=[('p',T[0]),('q',T[0]),('acc',T[1])]; W=T[1]
    m={'square':max(lo*lo,hi*hi),'two':max(lo*lo,hi*hi),'gap':(hi-lo)**2}[k]
    if k=='gap' and W[0]=='u': k='square'; m=hi*hi
    if k=='gap' and T==('i16','i32'): k='two'; m=max(lo*lo,hi*hi)
    pre={'square':f'let z = {W}(p) * {W}(p);','two':f'let z = {W}(p) * {W}(q);','gap':f'let d = {W}(p) - {W}(q);\nlet z = d * d;'}[k]
    lim=r.choice([HI-m,HI-m,HI-m-1,(HI-m)//2]); bad=r.choice([HI-m+1,HI-m+1,HI-1,HI])
    # a square is never negative, so its sum needs no bound below; the product of two signed numbers does
    low=W[0]=='i' and (k=='two' or r.random()<.3); L=-(HI//2); q=[x for x in q if x[0]!='q' or re.search(r'\(q\)',pre)]
    def f(c): return f'{pre}\nif (acc > {W}({c})'+(f' || acc < {W}({L})' if low else '')+f') {{ {W}(0) }} else {{ acc + z }}'
    def n(c): return f'{pre}\nlet fits = acc <= {W}({c})'+(f' && acc >= {W}({L})' if low else '')+f';\nif (fits) {{ acc + z }} else {{ {W}(0) }}'
    if T[0]=='u8' and k!='two' and r.random()<.5:      # the same sum in a loop
        q=[('s','span<read,u8>'),('q','u8'),('acc',W)]; pre=pre.replace(f'{W}(p)',f'{W}(read(element(s, i)))')
        if '(q)' not in pre: q.pop(1)
        w=lambda t: 'loop (i = usize(0), sum = acc) {\n    if (i >= len(s)) { break sum; } else { unit };\n'+ind(re.sub(r'\bacc\b','sum',t).replace(f'{{ {W}(0) }}',f'{{ break {W}(0); }}').replace('{ sum + z }','{ continue(i + usize(1), sum + z); }'))+'\n}'
        return q,W,{'direct':w(f(lim)),'named':w(n(lim)),'stale':w(r.choice((f,n))(bad))}
    return q,W,{'direct':f(lim),'named':n(lim),'stale':r.choice((f,n))(bad)}
def either(g):
    """not both have ended, and one has: so the other has not"""
    r=g.r; q=[('s','span<read,u8>'),('t','span<read,u8>'),('i','usize'),('j','usize')]; A,B='read(element(s, i))','read(element(t, j))'
    a,b=g.spell('i','<','len(s)'),g.spell('j','<','len(t)')
    d=lambda end,A,B: f'if ({end}) {{ return u8(0); }} else {{ unit }};\nif (i < len(s)) {{ {A} }} else {{ {B} }}'
    w=lambda end,A,B,x='x',y='y': f'let {x} = {a};\nlet {y} = {b};\nif ({end}) {{ return u8(0); }} else {{ unit }};\n'+(f'let first = if (x && y) {{ {A} <= {B} }} else {{ x }};\nif (first) {{ {A} }} else {{ {B} }}' if big else f'if (x) {{ {A} }} else {{ {B} }}')
    big=r.random()<.5; e=r.choice(['!x && !y','!{ x || y }'])
    bad=r.choice([lambda: w('!x && y',A,B),lambda: w(e,A,B,'y','x'),lambda: w(e,A.replace('i)','j)'),B),lambda: d('i >= len(s) && j > len(t)',A,B),lambda: d('i >= len(s) && i >= len(t)',A,B)])
    return q,'u8',{'direct':d('i >= len(s) && j >= len(t)',A,B),'named':w(e,A,B),'stale':bad()}
def through(g):
    """a relation that comes back through return"""
    r=g.r; k=r.choice(['least','inside','find','clamp']); q=[('s','span<read,u8>'),('t','span<read,u8>'),('n','usize')]
    if k=='least':
        g.fns.append('fn least(a: usize, b: usize) -> usize {\n    if (a < b) { return a; } else { unit };\n    b\n}'); F=lambda a,b,u: f'let m = {a};\nloop (i = usize(0), c = usize(0)) {{\n    if (i >= m) {{ break c; }} else {{ unit }};\n    if (read(element({b}, i)) == u8(0)) {{ continue(i + usize(1), c); }} else {{ continue(i + usize(1), c + usize(1)); }}\n}}'
        return q,'usize',{'direct':F('if (n < len(s)) { n } else { len(s) }','s',0),'named':F('least(n, len(s))','s',0),'stale':F(*r.choice([('least(n, len(s))','t'),('least(n, len(t))','s')]),0)}
    if k=='inside':
        g.fns.append('fn inside(s: span<read,u8>, i: usize) -> bool { i < len(s) }'); F=lambda c,b: f'let ok = {c};\nif (ok) {{ usize(read(element({b}, n))) }} else {{ usize(0) }}'
        return q,'usize',{'direct':'if (n < len(s)) { usize(read(element(s, n))) } else { usize(0) }','named':F('inside(s, n)','s'),'stale':F('inside(s, n)','t')}
    if k=='find':
        o=r.choice(['<','<=']); g.fns.append('fn find(s: span<read,u8>, x: u8) -> usize {\n    loop (i = usize(0)) {\n        if (i >= len(s)) { return len(s); } else { unit };\n        if (read(element(s, i)) == x) { return i; } else { unit };\n        continue(i + usize(1));\n    }\n}')
        F=lambda b,rel: f'let at = find(s, u8(1));\nlet found = at {rel} len({b});\nif (found) {{ usize(read(element({b}, at))) }} else {{ usize(0) }}'
        return q,'usize',{'direct':'let at = find(s, u8(1));\nif (at < len(s)) { usize(read(element(s, at))) } else { len(s) - at }','named':'let at = find(s, u8(1));\nlet rest = len(s) - at;\nrest','stale':F('s','<=')}
    hi=r.choice((3,8,10)); g.fns.append(f'fn clamp(a: usize) -> usize {{ if (a > usize({hi})) {{ usize({hi}) }} else {{ a }} }}')
    return q[2:],'usize',{'direct':f'let c = if (n > usize({hi})) {{ usize({hi}) }} else {{ n }};\nusize({hi}) - c','named':f'let c = clamp(n);\nusize({hi}) - c','stale':f'let c = clamp(n);\nusize({hi-1}) - c'}
FAM=dict(element=element,window=window,arith=arith,field=field,array=array,loops=loops,merge=merge,product=product,either=either,through=through)
STRUCT={'field':'struct Pos { at: usize, end: usize, seen: usize }\nfn move_on(p: ref<write,Pos>) -> unit { store(p@at, read(p@end)); }\n',
 'array':'struct Bag { data: HeapArray<u8>, used: usize }\nfn touch(h: ref<write,Bag>) -> unit { store(h@used, usize(0)); }\nfn renew(h: ref<write,Bag>) -> unit {\n    match try_heap_array<u8>(usize(1)) {\n        None => { unit },\n        Some(n) => { release_heap(replace(h@data, n)); },\n    };\n}\n'}
def make(seed):
    r=random.Random(seed); g=G(r); fam=r.choice(list(FAM)); x=FAM[fam](g); out={}
    if isinstance(x[2],dict): q,T,F=x; out=F
    else:
        q,T,pre,parts,use,other,changes=x[:7]; between=x[7] if len(x)>7 else None
        out['direct']=g.guard(' && '.join(parts),use,other); o=fam=='window' or fam=='arith'; l,c=g.name(parts,o); out['named']='\n'.join(l+([between] if between else [])+[g.guard(c,use,other)])
        k,b=changes[0]; l,c=g.name(parts,o)
        out['stale']='\n'.join(l+[g.guard(c,b,other)]) if k=='use' else '\n'.join(l+[b,g.guard(c,use,other)])
    head=STRUCT.get(fam,'')+''.join(f+'\n' for f in g.fns); sig=f'fn f({", ".join(f"{a}: {b}" for a,b in q)}) -> {T} {{\n'
    return fam,{k:head+sig+ind(v)+'\n}\n' for k,v in out.items()}
# ---- the truth
U=[0,1,2,3,TOP]
def heap(v): return pank.Heap('u8',[C(('u8',x)) for x in v])
SP=[[],[0],[1],[2,1],[0,1,0],[1,2,3]]
RG={'u8':(0,255),'i8':(-128,127),'u32':(0,2**32-1),'i32':(-2**31,2**31-1),'i64':(-2**63,2**63-1),'i16':(-32768,32767),'usize':(0,TOP)}
def values(n,t,text):
    if t.startswith('span'): return [lambda v=v,m=t[5:t.index(',')]: (lambda h: pank.Span(m,'u8',h.c,0,len(h.c),h))(heap(v)) for v in SP+([[255],[255,255]] if ' * ' in text else [])]
    if 'Pos' in t: return [lambda a=a,e=e: pank.Ref('write',C(pank.Rec('Pos',{'at':C(('usize',a)),'end':C(('usize',e)),'seen':C(('usize',0))}))) for a in (0,1,2,TOP) for e in (0,1,3,TOP)]
    if 'Bag' in t: return [lambda v=v,u=u: pank.Ref('write',C(pank.Rec('Bag',{'data':C(heap(v)),'used':C(('usize',u))}))) for v in SP for u in (0,1,2,5)]
    if t=='usize': return [lambda a=a: ('usize',a) for a in U+[TOP-1,8,9,10]]
    lo,hi=RG[t]; near=[int(x) for x in re.findall(r'\((-?\d+)\)',text) if lo<=int(x)<=hi]
    return [lambda a=a: (t,a) for a in sorted({lo,lo+1,-1 if lo else 0,0,1,2,hi//2,hi-1,hi,*near,*[x-1 for x in near if x>lo]})]
def truth(text):
    p=pank.Program(text); ps=p.p.fns['f'][0]
    for v in itertools.product(*[values(n,t,text) for n,t in ps]):
        p.steps=0; p.heaps=[]; a=[x() for x in v]
        try: p.run(0,'f',a)
        except pank.Trap as e:
            if 'assert' in str(e).lower(): continue            # a stop that the language defines
            return 'undefined',f'{e} at {[pank_show(x()) for x in v]}'
    return 'fine',None
def pank_show(x): return x[1] if isinstance(x,tuple) else [c.v[1] for c in x.c] if isinstance(x,pank.Span) else {k:pank_show(c.v) for k,c in x.c.v.f.items()} if isinstance(x,pank.Ref) else [c.v[1] for c in x.c]
def ck(c,p):
    b=time.time()
    try: q=subprocess.run([c,'--check',p],capture_output=True,text=True,timeout=120)
    except subprocess.TimeoutExpired: return 'TIMEOUT',120
    m=re.search(r'error\(\w+\)\[([A-Z0-9-]+)\]',q.stderr); return ('ok' if not q.returncode else m[1] if m and q.returncode==3 else f'crash {q.returncode}'),time.time()-b
def one(j):
    seed,i,cs,keep=j; fam,F=make(seed*1000003+i); o=[]
    with tempfile.TemporaryDirectory() as d:
        for k,t in F.items():
            p=pathlib.Path(keep or d)/f'{seed}-{i}-{k}.nl'; p.write_text(t); w,why=truth(t); o.append((f'{i}-{k}',fam,k,w,why,[ck(c,p) for c in cs]))
    return o
def main():
    A=sys.argv[1:]; opt=lambda n,d=None: (A.pop(A.index(n)+1),A.remove(n))[0] if n in A else d
    base=opt('--base'); jobs=int(opt('--jobs',4)); keep=opt('--keep')
    if A[0]=='--write': cs=[]; seed,n,keep=int(A[1]),int(A[2]),A[3]
    else: cs=[A[0]]+([base] if base else []); seed,n=int(A[1]),int(A[2])
    if keep: pathlib.Path(keep).mkdir(parents=True,exist_ok=True)
    with ProcessPoolExecutor(jobs) as ex: R=[x for o in ex.map(one,[(seed,i,cs,keep) for i in range(n)],chunksize=8) for x in o]
    if not cs: pathlib.Path(keep,'TRUTH.json').write_text(json.dumps({f'{seed}-{x[0]}.nl':x[1:5] for x in R},indent=0)); print(collections.Counter((x[2],x[3]) for x in R)); return
    print(f'{"family":9}{"form":8}{"fine":>6}{"passed":>8}'+(f'{"base":>8}' if base else '')+f'{"broken":>8}{"passed (FALSE)":>16}')
    for f in FAM:
        for k in('direct','named','stale'):
            X=[x for x in R if x[1]==f and x[2]==k]; ok=[x for x in X if x[3]=='fine']; no=[x for x in X if x[3]!='fine']; a=lambda S,z: sum(x[5][z][0]=='ok' for x in S)
            print(f'{f:9}{k:8}{len(ok):6}{a(ok,0):8}'+(f'{a(ok,1):8}' if base else '')+f'{len(no):8}{a(no,0):16}')
    print('FALSE',[x[0] for x in R if x[3]!='fine' and x[5][0][0]=='ok'])
    if base: print('LOST',[x[0] for x in R if x[5][1][0]=='ok'!=x[5][0][0]]); print('new',sum(x[5][0][0]=='ok'!=x[5][1][0] for x in R))
    print('codes of refused named, fine:',collections.Counter(x[5][0][0] for x in R if x[2]=='named' and x[3]=='fine' and x[5][0][0]!='ok').most_common(8))
    print('codes of refused direct, fine:',collections.Counter((x[1],x[5][0][0]) for x in R if x[2]=='direct' and x[3]=='fine' and x[5][0][0]!='ok').most_common(8))
    print('slowest s',max((round(x[5][0][1],2),x[0]) for x in R),'crash',[x[0] for x in R if any('crash' in y[0] for y in x[5])])
if __name__=='__main__': main()
