"""nested.py COMPILER OUT SEED COUNT: products that hold a HeapArray inside products (errata E9, PR 2666, #2662), random: 1-3 arrays, up to 4 levels, a link product beside them, carried by functions,
a sum, Option, `if`; read and exchanged through a ref to the inner product. The value, the allocations and the frees come from a model here; every allocation fails in turn; ASan and UBSan.
Each program also once with each fault; a fault counts as found only with the code that names it. Then the links: a link inside 0, 1, 2, 3 products, used before and after its storage ends."""
import sys,random,pathlib,subprocess,re,collections
from concurrent.futures import ThreadPoolExecutor
import measure as M
L='struct L { next: Option<ptr<L>>, k: u8 }\n'
FAULTS={'leak':{'P5-SCOPE-OBLIGATION'},'keep-inner':{'P5-SCOPE-OBLIGATION'},'keep-outer':{'P5-SCOPE-OBLIGATION'},'twice':{'P3-USE-AFTER-CONSUME'},'again':{'P3-USE-AFTER-CONSUME'},'after':{'P3-USE-AFTER-CONSUME'},'part':{'HEAP-ARRAY-EXCHANGE'},'copy-out':{'HEAP-ARRAY-EXCHANGE'},'live-span':{'HEAP-ARRAY-IN-USE'},'live-inner':{'HEAP-ARRAY-IN-USE'},'alias':{'SPAN-ELEMENT-BOUNDS'},'lose-old':None}
def gen(seed,fault=None):
    R=random.Random(seed); n=R.randint(1,3); vals=[R.randint(1,40) for _ in range(n)]; types=[]; decl=[]; cnt=[0]
    def leaf(i):
        nm=f'S{len(types)}'; types.append(nm); k=R.randint(0,9); f=[('d','HeapArray<u8>',f'a{i}'),('k','u8',f'u8({k})')]
        if R.random()<.3: f.append(('l','L',f'L {{ next: Option<ptr<L>>::None, k: u8({k}) }}'))
        R.shuffle(f); decl.append(f'struct {nm} {{ '+', '.join(f'{a}: {t}' for a,t,_ in f)+' }'); return nm,f'{nm} {{ '+', '.join(f'{a}: {e}' for a,_,e in f)+' }',[(a,None if t!='HeapArray<u8>' else i) for a,t,_ in f],[i]
    def wrap(ch):
        nm=f'S{len(types)}'; types.append(nm); f=[(f'h{j}',c) for j,c in enumerate(ch)]+[('k',None)]; R.shuffle(f)
        decl.append(f'struct {nm} {{ '+', '.join(f'{a}: {c[0] if c else "u8"}' for a,c in f)+' }'); return nm,f'{nm} {{ '+', '.join(f'{a}: {c[1] if c else "u8(1)"}' for a,c in f)+' }',[(a,c) for a,c in f],sum((c[3] for c in ch),[])
    N=[leaf(i) for i in range(n)]
    while len(N)>1: a=N.pop(R.randrange(len(N))); b=N.pop(R.randrange(len(N))); N.append(wrap([a,b]))
    root=N[0]
    for _ in range(R.randint(1 if n==1 else 0,2)): root=wrap([root])
    T=root[0]; fn=[]; B=[f'let v0 = {root[1]};']; v='v0'
    inner=next(c for _,c in root[2] if c and isinstance(c,tuple)); fld=next(a for a,c in root[2] if c is inner); I=inner[0]
    leafs=lambda c:[a for a,x in c[2] if isinstance(x,int)]
    for s in R.sample(['arg','sum','option','if','read','exchange'],R.randint(1,4)):
        cnt[0]+=1; m=cnt[0]; w=f'v{m}'
        if s=='arg': fn.append(f'fn f{m}(x: {T}) -> {T} {{ x }}'); B.append(f'let {w} = f{m}({v});'); v=w
        if s=='sum': decl.append(f'sum U{m} {{ Nil, Full({T}), }}'); fn.append(f'fn g{m}(x: {T}) -> U{m} {{ U{m}::Full(x) }}'); B.append(f'match g{m}({v}) {{ Nil => {{ usize(0) }}, Full({w}) => {{'); cnt.append(1); v=w
        if s=='option': B.append(f'let o{m} = Option<{T}>::Some({v}); match o{m} {{ None => {{ usize(0) }}, Some({w}) => {{'); cnt.append(1); v=w
        if s=='if': B.append(f'let {w} = if (c) {{ {v} }} else {{ {v} }};'); v=w
        if s in('read','exchange'):
            c,path=root,[]                                   # one field a step, through a function for each level
            while not leafs(c): a,c=R.choice([(a,x) for a,x in c[2] if x and isinstance(x,tuple)]); path.append((a,c))
            i=c[3][0]
            if s=='read':
                fn.append(f'fn r{m}(x: ref<read,{c[0]}>) -> u8 {{ let s = array_span(x@d); if (usize(0) < len(s)) {{ read(element(s, usize(0))) }} else {{ u8(0) }} }}'); q=f'r{m}'
            else:
                x=R.randint(1,40)
                fn.append(f'fn r{m}(x: ref<write,{c[0]}>, e: HeapArray<u8>) -> HeapArray<u8> {{ replace(x@d, e) }}'); q=f'r{m}'
            types_path=[root]+[p[1] for p in path]
            for j in range(len(path)-1,-1,-1):
                P=types_path[j][0]; a=path[j][0]; h=f'q{m}x{j}'
                fn.append(f'fn {h}(x: ref<read,{P}>) -> u8 {{ {q}(x@{a}) }}' if s=='read' else f'fn {h}(x: ref<write,{P}>, e: HeapArray<u8>) -> HeapArray<u8> {{ {q}(x@{a}, e) }}'); q=h
            if s=='read': B.append(f'let y{m} = loan_read({v}) {{ |r| {q}(r) }};'); B.append(f'let z{m} = usize(y{m});'); 
            else:
                B.append(f'let y{m} = match try_heap_array<u8>(usize(2)) {{ None => {{ false }}, Some(big) => {{ loan_write(big) {{ |w| store(element(array_span(w), usize(0)), u8({x})) }}; let old = loan_write({v}) {{ |r| {q}(r, big) }}; '+('' if fault=='lose-old' else 'release_heap(old); ')+'true }, };'); B.append(f'let z{m} = usize(0);')
    zs=[f'z{k}' for k in range(1,cnt[0]+1) if any(f'let z{k} ' in b for b in B)]
    # the end: outer before inner, otherwise any order
    E=[]; out=[]; open_=[(v,root)]; faults=dict(rel=None); last=None; kept=False
    if fault=='part': E.append(f'let p0 = {v}@{fld};')
    if fault=='copy-out': E.append(f'let p0 = loan_read({v}) {{ |r| read(r@{fld}) }};')
    if fault in('live-span','live-inner','alias'):
        if not leafs(inner): return None
        X={'live-span':f'fn bad(x: ref<write,{I}>, e: HeapArray<u8>) -> usize {{ let s = array_span(x@d); release_heap(replace(x@d, e)); len(s) }}',
         'live-inner':f'fn bad(x: ref<write,{T}>, e: HeapArray<u8>) -> usize {{ let p = x@{fld}; let q = x@{fld}; let s = array_span(p@d); release_heap(replace(q@d, e)); len(s) }}',
         'alias':f'fn bad(x: ref<write,{T}>, e: HeapArray<u8>) -> usize {{ bad2(x, x, e) }}\nfn bad2(x: ref<write,{T}>, y: ref<write,{T}>, e: HeapArray<u8>) -> usize {{ let p = x@{fld}; let q = y@{fld}; if (usize(0) < len(array_span(q@d))) {{ release_heap(replace(p@d, e)); usize(read(element(array_span(q@d), usize(0)))) }} else {{ release_heap(e); usize(0) }} }}'}
        fn.append(X[fault]); E.append(f'let p0 = match try_heap_array<u8>(usize(0)) {{ None => {{ usize(0) }}, Some(big) => {{ loan_write({v}) {{ |r| bad({"r@"+fld if fault=="live-span" else "r"}, big) }} }}, }};')
    if fault=='keep-outer': open_=[]
    k=0; rel=[]
    while open_ or rel:
        pick=R.randrange(len(open_)+len(rel))
        if pick<len(open_):
            x,c=open_.pop(pick)
            if fault=='keep-inner' and c is not root and not kept: kept=True; continue
            k+=1; E.append(f'let {c[0]} {{ '+', '.join(f'{a}: {a}{k}' for a,_ in c[2])+f' }} = {x};')
            if fault=='again' and c is root: E.append(f'let {c[0]} {{ '+', '.join(f'{a}: {a}9{k}' for a,_ in c[2])+f' }} = {x};')
            if fault=='after' and c is root: E.append(f'let p0 = loan_read({x}) {{ |r| read(r@k) }};')
            for a,y in c[2]:
                if isinstance(y,int): rel.append((f'{a}{k}',y))
                elif isinstance(y,tuple): open_.append((f'{a}{k}',y))
        else:
            x,i=rel.pop(pick-len(open_)); E.append(f'let t{i} = loan_read({x}) {{ |r| let s = array_span(r); if (usize(0) < len(s)) {{ read(element(s, usize(0))) }} else {{ u8(0) }} }};')
            if not(fault=='leak' and i==0): E.append(f'release_heap({x});')
            if fault=='twice' and i==0: E.append(f'release_heap({x});')
            out.append(f'usize(t{i})')
    if fault in('keep-inner','keep-outer','leak') and not kept and fault=='keep-inner': return None
    body='\n        '.join(B+E)+'\n        '+(' + '.join(out+zs) or 'usize(0)')+''.join(' }, }' for _ in cnt[1:])
    pre=''; post=''
    for i in range(n):
        pre+=f'    match try_heap_array<u8>(usize(2)) {{ None => {{ {"".join(f"release_heap(a{j}); " for j in range(i))}usize(0) }}, Some(a{i}) => {{\n        loan_write(a{i}) {{ |w| store(element(array_span(w), usize(0)), u8(IV{i})) }};\n'; post+=' }, }'
    if fault=='lose-old' and 'let old = ' not in body: return None
    return L+'\n'.join(decl+fn)+f'\nexport(c) fn go(c: bool, n: usize) -> usize {{\n{pre}        {body}{post}\n}}\n',n
# the model runs the same steps again: first values, exchanges that fail keep the old value
def build(seed,fault=None):
    g=gen(seed,fault)
    if not g: return None
    t,n=g; R=random.Random(seed); R.randint(1,3); iv=[R.randint(1,40) for _ in range(n)]
    for i,x in enumerate(iv): t=t.replace(f'IV{i}',str(x))
    ops=[]                                                    # read back from the text which leaf each step touches
    own={m[1]:int(m[2]) for m in re.finditer(r'(S\d+) \{(?:[^{}]|\{[^{}]*\})*?\bd: a(\d)',t)}
    for m in re.finditer(r'let y(\d+) = (loan_read|match)',t):
        q=m[1]; r=re.search(rf'fn r{q}\(x: ref<(read|write),(S\d+)>',t); ops.append((r[1],own[r[2]],int((re.search(rf'let y{q} = .*?u8\((\d+)\)\) \}}; let old',t) or [0,0])[1])))
    def run(f):
        if 0<f<=n: return 0,f
        v=iv[:]; s=0; a=n
        for k,i,x in ops:
            if k=='read': s+=v[i]
            else:
                a+=1
                if a!=f: v[i]=x
        return s+sum(v),a
    return t,run
def native(d,run):
    R=[]; A=run(0)[1]
    for c in(0,1):
        for f in range(A+1): v,a=run(f); R.append(f'b|=t({c},1u,{f},{v}u,{a});')
    (d/'m.c').write_text(M.H+'\n'.join(R)+'\nreturn b;}\n'); g=subprocess.run(['gcc','-std=c17','-O1','-g0','-fsanitize=address,undefined','-fno-sanitize-recover=all','-I.','l.c','m.c','-o','x',*('-Wl,--wrap='+x for x in('malloc','calloc','aligned_alloc','free'))],cwd=d,capture_output=True,text=True)
    if g.returncode: return 'BUILD '+g.stderr[:200]
    x=subprocess.run(['./x'],cwd=d,capture_output=True,text=True); return 'right' if x.returncode==0 else 'WRONG '+(x.stdout+x.stderr)[:200]
def one(j):
    c,O,s,f=j; b=build(s,f)
    if not b: return None
    d=O/f'{s}-{f or "good"}'; d.mkdir(parents=True,exist_ok=True); (d/'a.nl').write_text(b[0]); k=M.call(c,['--check','a.nl'],d); e=M.call(c,['--emit-c-library','l','a.nl'],d)
    return s,f,k[:3],e[:3],(native(d,b[1]) if e[0]==0 and not f else 'ACCEPTED' if f and 0 in(k[0],e[0]) else '-')
def link(depth,when,via='plain'):
    w=''.join(f'struct W{i} {{ h: {"L" if i==0 else f"W{i-1}"}, g: u8 }}\n' for i in range(depth)); v='L { next: Option<ptr<L>>::Some(pt), k: u8(4) }'
    for i in range(depth): v=f'W{i} {{ h: {v}, g: u8(1) }}'
    o='let x%d = w;'%depth+''.join(f' let W{i} {{ h: x{i}, g: g{i} }} = x{i+1};' for i in range(depth-1,-1,-1)); dom='other' if when=='other' else 'li'
    use=f'let y = match x0@next {{ None => {{ u8(0) }}, Some(q) => {{ loan_read({dom}) {{ |s| let z = ref_from_ptr(read, q, s); read(z@k) }} }}, }};'
    T=open(sys.argv[0].replace('nested.py','results/mtypes-used.py')).read(); fr=re.search(r"FREE_OWNER='''(.*?)'''",T,re.S)[1].split('= X;')[1].replace('life','li').replace('<u16>','<L>')
    fr=re.sub(r'\bat\b','pt',re.sub(r'\balloc\b','al',fr))
    b=o+' '+(use+' '+fr if when!='after' else fr+' let other2 = lifetime_domain(); '+use.replace('loan_read(li)','loan_read(other2)')+' finalize_domain(other2);')
    T=f'W{depth-1}' if depth else 'L'
    if via=='fn': w+=f'fn id(x: {T}) -> {T} {{ x }}\n'; b=b.replace('= w;','= id(w);',1)
    if via=='option': b=f'match Option<{T}>::Some(w) {{ None => {{ {fr} finalize_domain(other); unit }}, Some(w2) => {{ '+b.replace('= w;','= w2;',1)
    if via=='ref' and when!='after' and depth: b=b.replace(use,use.replace('match x0@next',f'match n0')); b=f'let n0 = loan_read(w{"@h"*(depth-1)}) {{ |r| let i0 = r@h; read(i0@next) }}; '+b if depth==1 else f'let n0 = loan_read(w) {{ |r0| '+''.join(f'let r{i+1} = r{i}@h; ' for i in range(depth))+f'read(r{depth}@next) }}; '+b
    return L+w+f'''fn main() -> unit {{ match try_allocate_one<L>() {{ None => {{ unit }}, Some(g) => {{
    let OneBacking {{ allocation: al, raw: rw }} = g; let se = into_slot<L>(rw); let li = lifetime_domain(); let other = lifetime_domain();
    let pt = loan_read(li) {{ |s| initialize(se, L {{ next: Option<ptr<L>>::None, k: u8(7) }}, s) }}; let w = {v};
    {b} finalize_domain(other); {"assert(y == u8(7));" if when=="before" else ""} unit {"}, }" if via=="option" else ""} }}, }} }}
'''
if __name__=='__main__':
    c,O,s0,n=M.os.path.abspath(sys.argv[1]),pathlib.Path(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]); J=[(c,O,s0+i,f) for i in range(n) for f in (None,*FAULTS)]
    with ThreadPoolExecutor(4) as x: R=[r for r in x.map(one,J) if r]
    G=[r for r in R if not r[1]]; C=collections.Counter; print('good',len(G),'| --check and C:',C((r[2][1],r[3][1]) for r in G).most_common(8),'| run:',C(r[4][:5] for r in G)); print([(r[0],r[4]) for r in G if r[4][:5] in('WRONG','BUILD')][:3])
    for f in FAULTS: B=[r for r in R if r[1]==f and next(g for g in G if g[0]==r[0])[3][0]==0]; print(f'{f:10} of programs that pass without it: {len(B)}, accepted {sum(r[4]=="ACCEPTED" for r in B)},',dict(C(r[2][1] for r in B)),'' if FAULTS[f] is None else f'other code: {[r[0] for r in B if r[2][1] not in FAULTS[f]][:5]}')
    for w in('before','after','other'):
        for via in('plain','fn','option','ref'):
            Q=[]
            for d in range(4):
                if via=='ref' and (w=='after' or d==0): continue
                p=O/f'link-{w}-{via}-{d}'; p.mkdir(exist_ok=True); (p/'a.nl').write_text(link(d,w,via)); k=M.call(c,['--check','a.nl'],p); e=M.call(c,['--emit-c17-to','p.c','a.nl'],p); r='-'
                if e[0]==0: g=subprocess.run(['gcc','-std=c17','-O1','-g0','-fsanitize=address,undefined','-fno-sanitize-recover=all','p.c','-o','p'],cwd=p,capture_output=True); r='BUILD' if g.returncode else 'right' if subprocess.run(['./p'],cwd=p,capture_output=True).returncode==0 else 'WRONG'
                Q.append((d,k[1],e[1],r))
            print('link used',{'before':'before its storage ends','after':'AFTER its storage ends','other':'with ANOTHER domain'}[w]+', carried',via+', (products around it, --check, C, run):',Q)
