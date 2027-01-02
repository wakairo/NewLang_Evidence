"""重ねた版（持ち主の土台、行8-2、語A）：linkを置く事と、その先の根を終える事を、1つの関数の中で組み合わせる総当たり。
軸：前のlink × 置き方2つまで（必ず、条件、先にreturn、くり返し）× r を終えるか（しない、その場、下の関数）× 終えた後の置き直し × 包む関数 × 見る物。正解は c の2通りをまねる。
usage: endlink36.py 基準 候補 [本体なし…] [-nN]    endlink36.py show 番号"""
import sys,subprocess,re,collections,itertools,os
from concurrent.futures import ThreadPoolExecutor
OP='Option<ptr<N>>'
H=f'''struct N {{ k: u8, next: {OP} }}
struct Two {{ r: ptr<N>, q: ptr<N>, a: Allocation, b: Allocation, d: LifetimeDomain }}
struct One {{ q: ptr<N>, b: Allocation, d: LifetimeDomain }}
fn end(r: ptr<N>, a: Allocation, d: LifetimeDomain) -> LifetimeDomain {{ let e = loan_exclusive_read(d) {{ |w| destroy(r, w) }}; deallocate(a, erase_slot<N>(e)); d }}
fn put(q: ptr<N>, v: {OP}, s: ref<read,LifetimeDomain>) -> unit {{ let w = ref_from_ptr(write, q, s); store(w@next, v) }}
'''
V={'N':OP+'::None','R':OP+'::Some(r)','Q':OP+'::Some(q)'}
U=[0]
def put(v,d='d',how='put'):
    U[0]+=1; i=U[0]
    return f'loan_read({d}) {{ |t| put(q, {V[v]}, t) }}; ' if how=='put' else f'loan_read({d}) {{ |t| let w{i} = ref_from_ptr(write, q, t); store(w{i}@next, {V[v]}) }}; '
WAY=['','必ず','条件','条件の逆','くり返し']
def op(w,v,d,how):
    p=put(v,d,how)
    return {'':'','必ず':p,'条件':f'if (c) {{ {p}unit }} else {{ unit }}; ','条件の逆':f'if (c) {{ unit }} else {{ {p}unit }}; ','くり返し':f'let j{U[0]} = loop (i = u8(0)) {{ if (i < u8(2)) {{ {p}continue(i + u8(1)); }} else {{ break i; }} }}; '}[w]
def does(w,v,l,c): return v if w in('必ず','くり返し') or (w=='条件' and c) or (w=='条件の逆' and not c) else l
OBS=['見ない','先を読む','先に書く','Noneで番号','前のrを読む']
def cases():
    for how,init,(w1,v1),(w2,v2),en,(w3,v3),early,wrap,ob in itertools.product(('put','その場'),'NR',[(w,v) for w in WAY[1:] for v in 'NRQ'],[('',' ')]+[(w,v) for w in ('必ず','条件') for v in 'NR'],('しない','その場','関数'),[('',' ')]+[(w,v) for w in('必ず','条件','条件の逆') for v in 'NQ'],(0,1),(0,1),OBS):
        if en=='しない' and w3: continue
        if how=='その場' and wrap: continue
        yield how,init,w1,v1,w2,v2,en,w3,v3,early,wrap,ob
def text(x):
    how,init,w1,v1,w2,v2,en,w3,v3,early,wrap,ob=x; U[0]=0; R='Two' if en=='しない' else 'One'
    pre=op(w1,v1 if v1!=' ' else 'N','d',how)
    def rest(w2,v2):
        a=op(w2,v2 if v2!=' ' else 'N','d',how)
        if en=='しない': return a,'Two { r: r, q: q, a: a, b: b, d: d }'
        a+='let g = end(r, a, d); ' if en=='関数' else 'let e = loan_exclusive_read(d) { |w| destroy(r, w) }; deallocate(a, erase_slot<N>(e)); '
        g='g' if en=='関数' else 'd'; a+=op(w3,v3 if v3!=' ' else 'N',g,how); return a,f'One {{ q: q, b: b, d: {g} }}'
    s,e=rest(w2,v2)
    if early: s0,e0=rest('',' '); body=f'if (c) {{ {s0}return {e0}; }} else {{ unit }}; {s}{e}'
    else: body=s+e
    F=f'fn f(o: Two, c: bool) -> {R} {{ let Two {{ r, q, a, b, d }} = o; {pre}{body} }}\n'
    if wrap: F+=f'fn h(o: Two, c: bool) -> {R} {{ f(o, c) }}\n'
    bad=False
    for c in(True,False):
        l=does(w1,v1,init,c); alive=en=='しない'; r=1; q=1
        if not(early and c): l=does(w2,v2,l,c)
        l=does(w3,v3,l,c)
        if ob=='先を読む' and l=='R' and not alive: bad=True
        if ob=='先に書く':
            if l=='R':
                if not alive: bad=True
                r=9
            if l=='Q': q=9
            bad|=(q>3) or (alive and r>3)
        if ob=='Noneで番号' and l!='N': bad=True
        if ob=='前のrを読む' and not alive: bad=True
    use={'見ない':'','先を読む':'let m = loan_read(d) { |t| let w = ref_from_ptr(read, q, t); read(w@next) }; match m { None => { unit }, Some(z) => { let y = loan_read(d) { |t| let w = ref_from_ptr(read, z, t); read(w@k) }; unit }, }; ',
     '先に書く':'let m = loan_read(d) { |t| let w = ref_from_ptr(read, q, t); read(w@next) }; match m { None => { unit }, Some(z) => { loan_read(d) { |t| let w = ref_from_ptr(write, z, t); store(w@k, u8(9)) } }, }; let y = loan_read(d) { |t| let w = ref_from_ptr(read, q, t); read(w@k) }; AT '+('let x = loan_read(d) { |t| let w = ref_from_ptr(read, r, t); read(w@k) }; BT ' if en=='しない' else ''),
     'Noneで番号':'let m = loan_read(d) { |t| let w = ref_from_ptr(read, q, t); read(w@next) }; let y = match m { None => { u8(1) }, Some(z) => { u8(9) }, }; AT ',
     '前のrを読む':'let y = loan_read(d) { |t| let w = ref_from_ptr(read, r0, t); read(w@k) }; '}[ob]
    for n,v in(('AT','y'),('BT','x')): use=use.replace(n+' ',f'let t{n} = Array<u8,4> {{ u8(1), u8(2), u8(3), u8(4) }}; let z{n} = loan_read(t{n}) {{ |s| read(element(array_span(s), usize({v}))) }}; ')
    un='Two { r, q, a, b, d }' if en=='しない' else 'One { q, b, d }'
    fin=('let er = loan_exclusive_read(d) { |w| destroy(r, w) }; deallocate(a, erase_slot<N>(er)); ' if en=='しない' else '')+'let eq = loan_exclusive_read(d) { |w| destroy(q, w) }; deallocate(b, erase_slot<N>(eq)); finalize_domain(d)'
    M=f'''fn use_it(g: OneBacking, j: OneBacking, c: bool) -> unit {{ let OneBacking {{ allocation: a0, raw: x0 }} = g; let OneBacking {{ allocation: b0, raw: y0 }} = j; let d0 = lifetime_domain(); let s0 = into_slot<N>(x0); let u0 = into_slot<N>(y0);
 let r0 = loan_read(d0) {{ |t| initialize(s0, N {{ k: u8(1), next: {OP}::None }}, t) }}; let q0 = loan_read(d0) {{ |t| initialize(u0, N {{ k: u8(1), next: {OP}::{"None" if init=="N" else "Some(r0)"} }}, t) }};
 let {un} = {"h" if wrap else "f"}(Two {{ r: r0, q: q0, a: a0, b: b0, d: d0 }}, c); {use}{fin} }}
fn main() -> unit {{ match try_allocate_one<N>() {{ None => {{ unit }}, Some(g) => {{ match try_allocate_one<N>() {{ None => {{ let OneBacking {{ allocation, raw }} = g; deallocate(allocation, raw) }}, Some(j) => {{ use_it(g, j, true) }}, }} }}, }} }}
'''
    return not bad,H+F+M
def run(b,t):
    p=subprocess.run([b,'--check','/dev/stdin'],input=t,capture_output=True,text=True); m=re.search(r'\[([A-Z0-9-]+)\]',p.stderr); return 'ok' if not p.returncode else m.group(1) if m else p.stderr[:90]
if __name__=='__main__':
    L=list(cases())
    if sys.argv[1]=='show': x=L[int(sys.argv[2])]; ok,t=text(x); print('//',ok,x); print(t); sys.exit()
    n=1; B=[]
    for a in sys.argv[1:]:
        if a.startswith('-n'): n=int(a[2:])
        else: B.append(a)
    C=collections.Counter(); ex=collections.defaultdict(list)
    def one(i): ok,t=text(L[i]); return i,ok,[run(b,t) for b in B]
    I=range(0,len(L),n); print(len(L),'本の中の',len(I),'本')
    TX=[text(L[i]) for i in I]
    def one(z): i,(ok,t)=z; return i,ok,[run(b,t) for b in B]
    with ThreadPoolExecutor(4) as e:
        for i,ok,r in e.map(one,zip(I,TX)):
            for j,a in enumerate(r):
                C['良' if ok else '悪',j,a]+=1
                if a=='ok' and not ok: ex['!!! 誤受理',j].append(i)
                if j and ok and a!='ok' and r[0]=='ok': ex['失う良',j,a].append(i)
                if j and ok and a=='ok' and r[0]!='ok': ex['新しい良',j].append(i)
    for k,v in sorted(C.items(),key=str): print(*k,v)
    for k,v in ex.items(): print(*k,len(v),v[:5])
