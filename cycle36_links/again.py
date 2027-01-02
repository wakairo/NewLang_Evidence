"""again.py OLD NEW BARE SEED N : a pointer that is followed again after an arm, a loop, a call or an early return changed what it leads to.
One wrong number is left in each program. What NEW or BARE accepts runs under ASan."""
import random,sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import ways
OP='Option<ptr<N>>'
SIG=f'p: ptr<N>, q: ptr<N>, o: {OP}, v: u8, c: bool, e: bool, s: ref<read,LifetimeDomain>'
def make(seed):
    r=random.Random(seed); n=[0]
    def new(): n[0]+=1; return n[0]
    def val(): return r.choice(['v']+[f'u8({x})' for x in (0,1,2,3)])
    def change(x,ts):
        i=new(); W=f'let w{i} = ref_from_ptr(write, {x}, s); '
        k=r.random()
        if k<.7:
            y=r.choice([f'{OP}::Some({t})' for t in ts]*2+[f'{OP}::None','o'])
            return '{ '+W+f'let o{i} = replace(w{i}@next, {y}); unit }};'
        return '{ '+W+f'store(w{i}@k, {val()}) }};'
    def loop(t):
        i=new(); return f'loop (lp{i} = u8(0)) {{ if (lp{i} < u8({r.choice([1,2])})) {{ {t} continue(lp{i} + u8(1)); }} else {{ break unit; }} }};'
    def box(t,fs,depth=0):
        if r.random()<.15 and depth<1: return loop(box(t,fs,1))
        k=r.random()
        if k<.3: return f'if ({r.choice("ce")}) {{ {t} unit }} else {{ unit }};'
        if k<.45: return f'if ({r.choice("ce")}) {{ unit }} else {{ {t} unit }};'
        if k<.6: return f'match o {{ None => {{ {t} unit }}, Some(m{new()}) => {{ unit }}, }};'
        if k<.7: return f'match o {{ None => {{ unit }}, Some(m{new()}) => {{ {t} unit }}, }};'
        if k<.8: return f'if (c) {{ {t} return RET; }} else {{ unit }};'
        if k<.9 and depth<1: return box(box(t,fs,1),fs,1)
        if fs: return f'{r.choice(fs)}({", ".join(r.sample(["p","q"],2))}, {r.choice(["o",OP+"::None",OP+"::Some(p)",OP+"::Some(q)"])}, {val()}, {r.choice(["c","e","true","false"])}, {r.choice(["c","e"])}, s);'
        return t
    def act(x,fs,depth=0):
        i=new()
        def on(y):
            k=r.random()
            if k<.45: return '{ '+f'let a{i} = ref_from_ptr(write, {y}, s); store(a{i}@k, {val()}) }};'
            if k<.6: return change(y,['p','q',y])
            if k<.75 and depth<1: return act(y,fs,1)
            if fs: return f'{r.choice(fs)}({y}, {r.choice(["p","q",y])}, {r.choice(["o",OP+"::None"])}, {val()}, {r.choice(["c","true"])}, e, s);'
            return '{ '+f'let a{i} = ref_from_ptr(write, {y}, s); store(a{i}@k, {val()}) }};'
        if r.random()<.25: return on(x)
        return f'match {{ let r{i} = ref_from_ptr(read, {x}, s); read(r{i}@next) }} {{ None => {{ unit }}, Some(n{i}) => {{ {on(f"n{i}")} unit }}, }};'
    src='struct N { k: u8, next: '+OP+' }\n'; fs=[]; gs=[]
    for j in range(r.randint(1,3)):
        x=r.choice('pq'); ts=['p','q']; b=''
        if r.random()<.25: b+=act(r.choice('pq'),fs)+' '
        b+=box(change(x,ts),fs)+' '
        if r.random()<.3: b+=box(change(r.choice('pq'),ts),fs)+' '
        b+=act(x if r.random()<.8 else r.choice('pq'),fs)
        if r.random()<.25: b+=' '+act(r.choice('pq'),fs)
        if r.random()<.15: b=loop(act(x,fs)+' '+change(x,ts)) if r.random()<.5 else loop(b)
        src+=f'fn f{j}({SIG}) -> unit {{ {b.replace("RET","unit")} unit }}\n'; fs.append(f'f{j}')
    # a function that gives back what it finds there afterwards
    x=r.choice('pq'); i=new()
    look=f'{{ let y{i} = ref_from_ptr(read, {x}, s); read(y{i}@k) }}'
    if r.random()<.6: look=f'match {{ let y{i} = ref_from_ptr(read, {x}, s); read(y{i}@next) }} {{ None => {{ {val()} }}, Some(h{i}) => {{ let y{i+900} = ref_from_ptr(read, h{i}, s); read(y{i+900}@k) }}, }}'
    src+=f'fn g({SIG}) -> u8 {{ {box(change(x,["p","q"]),fs).replace("RET",val())} {look} }}\n'
    names='abd'; opts=[f'{OP}::None','lo']+[f'{OP}::Some({y})' for y in names]
    def call(f): a,b=r.sample(names,2); return f'{f}({a}, {b}, {r.choice(opts)}, u8({r.choice([0,1,2,3])}), {r.choice(["c0","c1","true","false"])}, {r.choice(["c0","c1","true"])}, s)'
    st=[f'loan_read(dm) {{ |s| {call(r.choice(fs))}; unit }};' for _ in range(r.randint(1,2))]
    T='let t = Array<u8,4> { u8(1), u8(2), u8(3), u8(4) }; '
    if r.random()<.35: k=f'loan_read(dm) {{ |s| {call("g")} }}'
    else: k=f'loan_read(dm) {{ |s| let z = ref_from_ptr(read, {r.choice(names)}, s); read(z@k) }}'
    def kill(x): return f'let z{x} = loan_exclusive_read(dm) {{ |x| destroy({x}, x) }}; deallocate(m{x}, erase_slot<N>(z{x}));'
    inner=f'let lo = if (c1) {{ {OP}::Some({r.choice(names)}) }} else {{ {OP}::None }}; '+' '.join(st)+f' let k = {k}; {T}let u = loan_read(t) {{ |z| read(element(array_span(z), usize(k))) }}; '+' '.join(kill(x) for x in names)+' u'
    for j,x in reversed(list(enumerate(names))):
        init=r.choice([f'{OP}::None']+[f'{OP}::Some({y})' for y in names[:j]])
        clean=' '.join(kill(y) for y in names[:j])
        inner=f'match try_allocate_one<N>() {{ None => {{ {clean} u8(0) }}, Some(g{x}) => {{ let OneBacking {{ allocation: m{x}, raw: w{x} }} = g{x}; let e{x} = into_slot<N>(w{x}); let {x} = loan_read(dm) {{ |s| initialize(e{x}, N {{ k: u8({r.choice([0,1,2,3])}), next: {init} }}, s) }}; {inner} }}, }}'
    src+=f'export(c) fn go(c0: bool, c1: bool) -> u8 {{ let dm = lifetime_domain(); let out = {inner}; finalize_domain(dm); out }}\nfn main() -> unit {{ unit }}\n'
    import re
    head=src.index('\nfn f0'); tail=src.index('let t = Array')
    lit=[m for m in re.finditer(r'u8\([0-3]\)',src) if head<m.start()<tail]
    at=r.choice(lit) if lit else None
    return src[:at.start()]+'u8(6)'+src[at.end():] if at else src
ways.make=make
if __name__=='__main__': ways.main()
