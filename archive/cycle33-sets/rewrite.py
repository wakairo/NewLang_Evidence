"""rewrite.py OUT [--hidden SEED COUNT]: the programs of #2665. One owner out of two is chosen at run time and the other one is ended; then the same program is written
in other ways that mean the same. Writes OUT/good, OUT/bad, OUT/ladder (.nl) and OUT/LIST.tsv: folder, name, kind of owner, base, rewrites, in the line of #2665 or extra, sha256.
Two kinds of owner with the same functions open, close, pass: `ptr` (ptr + Allocation + LifetimeDomain) and `heap` (HeapArray).
Each program has `export(c) fn go(c: bool, n: usize) -> usize`. The value it must give, for every c and n and every allocation that fails, is computed here (run), not by a compiler."""
import sys,random,itertools,hashlib,pathlib
PTR='''struct Page { no: u8 }
struct Keep { at: ptr<Page>, mem: Allocation, life: LifetimeDomain }
sum Slot { Empty, Full(Keep), }
fn open(v: u8) -> Slot {
    match try_allocate_one<Page>() {
        None => { Slot::Empty },
        Some(grant) => {
            let OneBacking { allocation: mem, raw } = grant;
            let place = into_slot<Page>(raw);
            let life = lifetime_domain();
            let at = loan_read(life) { |stable| initialize(place, Page { no: v }, stable) };
            Slot::Full(Keep { at: at, mem: mem, life: life })
        },
    }
}
fn end(k: Keep) -> u8 {
    let Keep { at, mem, life } = k;
    let page = loan_read(life) { |stable| let here = ref_from_ptr(read, at, stable); read(here) };
    let gone = loan_exclusive_read(life) { |ending| destroy(at, ending) };
    let all = erase_slot<Page>(gone);
    finalize_domain(life);
    deallocate(mem, all);
    page@no
}
'''
HEAP='''struct Keep { data: HeapArray<u8>, no: u8 }
sum Slot { Empty, Full(Keep), }
fn open(v: u8) -> Slot {
    match try_heap_array<u8>(usize(3)) { None => { Slot::Empty }, Some(d) => { Slot::Full(Keep { data: d, no: v }) }, }
}
fn end(k: Keep) -> u8 { let Keep { data, no } = k; release_heap(data); no }
'''
INL={'ptr':PTR[PTR.index('    let Keep {'):PTR.rindex('}')],'heap':'    let Keep { data, no } = z; release_heap(data); no\n'}
COMMON='''fn close(s: Slot) -> u8 { match s { Empty => { u8(0) }, Full(k) => { end(k) }, } }
fn probe(n: usize) -> bool { n % usize(2) == usize(0) }
fn twice(x: usize) -> usize { { x % usize(50) } * usize(2) }
fn pass(s: Slot) -> Slot { s }
sum Side { Left, Right, }
'''
# ---- the model: S has the input, the allocations, and the owners by name; an owner is None (the allocation failed) or its number
class M:
    def __init__(s,c,n,fail): s.c,s.n,s.i,s.fail,s.count,s.live=c,n,0,fail,0,0; s.o={}
    def open(s,name,v):
        s.count+=1; ok=s.count!=s.fail; s.live+=ok; s.o[name]=v if ok else None
    def close(s,name):
        v=s.o.pop(name); s.live-=v is not None; return v or 0
    def move(s,a,b): s.o[b]=s.o.pop(a)
BASES={  # name: condition in Pank, in the model; `b` form of the choice
 'param':('c',lambda m:m.c),'compare':('n > usize(3)',lambda m:m.n>3),'call-first':('probe(n) && c',lambda m:m.n%2==0 and m.c),'call-last':('c && probe(n)',lambda m:m.c and m.n%2==0),
 'side':('match',lambda m:m.c),'of-alloc':('own',lambda m:m.o['a'] is not None),'three':('c',lambda m:m.c),'inline-arms':('c',lambda m:m.c)}
MIDS={  # text, effect on the extra sum
 'calc':('let m0 = n % usize(7);','m0',lambda m:m.n%7),'assert':('assert(n % usize(2) < usize(2));',None,None),'call':('let m2 = twice(n);','m2',lambda m:m.n%50*2),
 'open':('let d3 = open(u8(7)); let m3 = close(d3);','usize(m3)','open'),'over':('let d4 = open(u8(8));','usize(close(d4))','over'),
 'if':('let m5 = if (n > usize(2)) { usize(3) } else { usize(4) };','m5',lambda m:3 if m.n>2 else 4),
 'loop':('let m6 = loop (j = usize(0)) { if (j >= usize(3)) { break j; } else { unit }; continue(j + usize(1)); };','m6',lambda m:3)}
NAMES=('rename','pass','match','block'); SPLIT=('choose','finish','inline'); LOOPS=('body','turn'); EXTRA={'name-block','swap'}
REW=[*('mid-'+k for k in MIDS),*('name-'+k for k in NAMES),*('split-'+k for k in SPLIT),*('loop-'+k for k in LOOPS),'swap']
def slot(r): return r.split('-')[0]
FAULTS=('leak','twice','other','other-first','arm-leaks','arm-ends-chosen','old-name')
def build(kind,base,rw,fault=None):
    """the text, and run(c,n,fail) -> (value, allocations)"""
    rw=list(rw); ct,cf=BASES[base]; turn='loop-turn' in rw; loop=turn or 'loop-body' in rw; names=[r[5:] for r in rw if r[:5]=='name-']; mids=[r[4:] for r in rw if r[:4]=='mid-']
    if turn and base not in('side','of-alloc'): ct,cf='i == usize(0)',lambda m:m.i==0
    three=base=='three'; fn=''; L=[]; A=('a','b')
    def cl(v,w): return f'let {v} = '+(f'match {w} {{ Empty => {{ u8(0) }}, Full(z) => {{\n{INL[kind].replace("= k;","= z;")}    }}, }};' if base=='inline-arms' else f'close({w});')
    first,second=(cl('x','b')+' a',cl('y','a')+' b')
    if fault=='arm-leaks': first='a'
    if fault=='arm-ends-chosen': first=cl('x','a')+' a'
    swap='swap' in rw
    L+=['let a = open(u8(5));']
    L+=['let b = open(u8(6));']
    def choice(ct):
        if ct=='own':   # whether the first allocation worked decides
            g=f'Full(z) => {{ '+('' if fault=='arm-leaks' else cl('x','b')+' ')+'Slot::Full(z) },'; e='Empty => { b },'
            return f'match a {{ {g} {e} }}' if swap else f'match a {{ {e} {g} }}'
        if ct=='match': return f'match side {{ Left => {{ {first} }}, Right => {{ {second} }}, }}' if not swap else f'match side {{ Right => {{ {second} }}, Left => {{ {first} }}, }}'
        return f'if ({ct}) {{ {first} }} else {{ {second} }}' if not swap else f'if (!{{ {ct} }}) {{ {second} }} else {{ {first} }}'
    if base=='side': L+=['let side = if (c) { Side::Left } else { Side::Right };']
    K='k0' if three else 'k'
    if 'split-choose' in rw:
        if ct=='own': fn+=f'fn choose(a: Slot, b: Slot) -> Slot {{ {choice(ct)} }}\n'; L+=[f'let {K} = choose(a, b);']
        elif ct=='match': fn+=f'fn choose(a: Slot, b: Slot, side: Side) -> Slot {{ {choice(ct)} }}\n'; L+=[f'let {K} = choose(a, b, side);']
        else: fn+=f'fn choose(a: Slot, b: Slot, t: bool) -> Slot {{ {choice("t")} }}\n'; L+=[f'let {K} = choose(a, b, {ct});']
    else: L+=[f'let {K} = {choice(ct)};']
    if three:   # the chosen one stays alive and takes part in the next choice
        L+=['let e = open(u8(9));','let k = '+('choose2(k0, e, n);' if 'split-choose' in rw else 'if (n % usize(3) == usize(0)) { let x = close(e); k0 } else { let y = close(k0); e };')]
        if 'split-choose' in rw: fn+='fn choose2(k: Slot, e: Slot, n: usize) -> Slot { if (n % usize(3) == usize(0)) { let x = close(e); k } else { let y = close(k); e } }\n'
    cur='k'; E=['usize(r)']; tail=[]
    if fault=='other-first': L+=['let bad = close(b);']
    for m in mids:
        t,e,_=MIDS[m]; L+=[t]
        if m=='over': tail+=['let m4 = close(d4);']; e='usize(m4)'
        if e: E+=[e]
    for j,w in enumerate(names):
        q=f'q{j}'
        L+=[{'rename':f'let {q} = {cur};','pass':f'let {q} = pass({cur});','match':f'let {q} = match {cur} {{ Empty => {{ Slot::Empty }}, Full(z) => {{ Slot::Full(z) }}, }};',
             'block':f'let {q} = {{ {cur} }};'}[w]]; cur=q
    if 'split-finish' in rw: fn+='fn finish(s: Slot) -> u8 { '+(f'match s {{ Empty => {{ u8(0) }}, Full(z) => {{\n{INL[kind].replace("= k;","= z;")}    }}, }}' if 'split-inline' in rw else 'let r = close(s); r')+' }\n'; rel=f'let r = finish({cur});'
    elif 'split-inline' in rw: rel=f'let r = match {cur} {{ Empty => {{ u8(0) }}, Full(z) => {{\n{INL[kind].replace("= k;","= z;")}    }}, }};'
    else: rel=f'let r = close({cur});'
    if fault=='leak': rel='let r = u8(1);'
    L+=[rel]
    if fault=='twice': L+=[f'let bad = close({cur});']
    if fault=='old-name': L+=['let late = k; let bad = close(late);']
    if fault=='other': L+=['let bad = close(b);']
    L+=tail; res=' + '.join(E); P='    '
    if loop: body=f'    loop (i = usize(0), sum = usize(0)) {{\n        if (i >= usize(2)) {{ return sum; }} else {{ unit }};\n        '+'\n        '.join(L)+f'\n        continue(i + usize(1), {{ sum + {res} }} % usize(1000));\n    }}\n'
    else: body=P+('\n'+P).join(L)+f'\n    {res}\n'
    text={'ptr':PTR,'heap':HEAP}[kind]+COMMON+fn+'export(c) fn go(c: bool, n: usize) -> usize {\n'+body+'}\n'
    def once(m):
        m.open('a',5); m.open('b',6); t=cf(m)
        m.close('b' if t else 'a'); m.move('a' if t else 'b','k')
        if three:
            m.open('e',9)
            if m.n%3==0: m.close('e')
            else: m.close('k'); m.move('e','k')
        x=0
        for w in mids:
            f=MIDS[w][2]
            if f=='open': m.open('d',7); x+=m.close('d')
            elif f=='over': m.open('d4',8)
            elif f: x+=f(m)
        x+=m.close('k')
        if 'over' in mids: x+=m.close('d4')
        return x
    def run(c,n,fail):
        m=M(c,n,fail); s=0
        for i in range(2 if loop else 1): m.i=i; s+=once(m); s=s%1000 if loop else s
        assert m.live==0 and not m.o; return s,m.count
    return text,run
def allowed(rw):
    s=[r for r in rw if r[:5]=='loop-']
    return len(s)<2 and len(set(rw))==len(rw)
def ladder(kind,n,shape):
    """n choices at run time; `side`: all chosen ones stay alive until the last choice; `chain`: the chosen one takes part in the next choice. The bits of x decide."""
    F=('fn choose(a: Slot, b: Slot, t: bool) -> Slot { if (t) { let x = close(b); a } else { let y = close(a); b } }\n' if 'fn' in shape else ''); B=[]; bit=lambda i:f'{{ n / usize({1<<i}) }} % usize(2) == usize(1)'
    pick=lambda a,b,i:f'choose({a}, {b}, {bit(i)})' if F else f'if ({bit(i)}) {{ let x = close({b}); {a} }} else {{ let y = close({a}); {b} }}'
    if 'chain' in shape:
        B=['let k0 = open(u8(1));']+[f'let o{i} = open(u8({i+2})); let k{i+1} = {pick(f"k{i}",f"o{i}",i)};' for i in range(n)]+[f'let r = close(k{n});','usize(r)']
        def val(x,f):
            m=M(0,x,f); m.open('k',1)
            for i in range(n):
                m.open('o',i+2)
                if x>>i&1: m.close('o')
                else: m.close('k'); m.move('o','k')
            return m.close('k'),m.count
    else:
        B=[f'let a{i} = open(u8({i+1})); let b{i} = open(u8({i+21})); let k{i} = {pick(f"a{i}",f"b{i}",i)};' for i in range(n)]+[f'let r{i} = close(k{i});' for i in (range(n) if 'back' not in shape else reversed(range(n)))]+[' + '.join(f'usize(r{i})' for i in range(n))]
        def val(x,f):
            m=M(0,x,f)
            for i in range(n): m.open(f'a{i}',i+1); m.open(f'b{i}',i+21); t=x>>i&1; m.close(f'b{i}' if t else f'a{i}'); m.move(f'a{i}' if t else f'b{i}',f'k{i}')
            return sum(m.close(f'k{i}') for i in range(n)),m.count
    return {'ptr':PTR,'heap':HEAP}[kind]+COMMON+F+'export(c) fn go(c: bool, n: usize) -> usize {\n    '+'\n    '.join(B)+'\n}\n',lambda c,x,f:val(x,f)
SHAPES=('side','side-back','side-fn','chain','chain-fn'); STEPS=(1,2,3,4,6,8)
def every():
    """folder, name, kind, base, rewrites, fault"""
    for kind in('ptr','heap'):
        for base in BASES:
            yield 'good',f'{kind}.{base}',kind,base,(),None
            for k in(1,2):
                for rw in itertools.combinations(REW,k):
                    if allowed(rw): yield 'good','.'.join((kind,base)+rw),kind,base,rw,None
        for base in('param','call-first','three'):
            for f in FAULTS:
                for rw in [(),*((r,) for r in REW),*[w for i,w in enumerate(x for x in itertools.combinations(REW,2) if allowed(x)) if i%9==FAULTS.index(f)]]: yield 'bad','.'.join((kind,base,f)+rw),kind,base,rw,f
def hidden(seed,count):
    """three to five rewrites at a time"""
    r=random.Random(seed); seen=set()
    while len(seen)<count:
        base=r.choice([*BASES]); rw=tuple(r.sample(REW,r.choice((3,3,4,5)))); f=r.choice((None,None,None,*FAULTS[:3])) 
        if not allowed(rw) or (base,rw,f) in seen: continue
        seen.add((base,rw,f))
        for kind in('ptr','heap'): yield 'bad' if f else 'good','.'.join((kind,base)+((f,) if f else ())+rw),kind,base,rw,f
if __name__=='__main__':
    O=pathlib.Path(sys.argv[1]); R=[]; H='--hidden' in sys.argv
    for d,name,kind,base,rw,f in (hidden(sys.argv[3],int(sys.argv[4])) if H else every()):
        t,_=build(kind,base,rw,f); (O/d).mkdir(parents=True,exist_ok=True); (O/d/(name+'.nl')).write_text(t)
        R.append((d,name,kind,base,' '.join(rw) or '-','extra' if set(rw)&EXTRA else 'line',hashlib.sha256(t.encode()).hexdigest()))
    for kind in() if H else ('ptr','heap'):
        for s in SHAPES:
            for n in STEPS: t,_=ladder(kind,n,s); (O/'ladder').mkdir(exist_ok=True); (O/'ladder'/f'{kind}.{s}.{n}.nl').write_text(t); R.append(('ladder',f'{kind}.{s}.{n}',kind,s,str(n),'line',hashlib.sha256(t.encode()).hexdigest()))
    L=''.join('\t'.join(r)+'\n' for r in R); (O/'LIST.tsv').write_text(L); import collections
    print(len(R),dict(collections.Counter(r[0]+' '+r[2] for r in R)),'sha256 of LIST.tsv',hashlib.sha256(L.encode()).hexdigest())
