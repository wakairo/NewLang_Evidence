"""late.py の、確保した場所の版。ptr で指す先の中身、リンクの先、ptr そのものが、数周かけて替わる。python3 lateptr.py [-v] newlangc…"""
import sys,collections,re
from concurrent.futures import ThreadPoolExecutor
import run
from late import IDX
L=[]; ND='struct P { a: u8, b: u8 }\nstruct Node { seal: u8, next: Option<ptr<Node>> }\n'
R=lambda p,f='':f'loan_read(dm) {{ |s| let r = ref_from_ptr(read, {p}, s); read(r{f}) }}'
W=lambda p,v,f='':f'loan_read(dm) {{ |s| let w = ref_from_ptr(write, {p}, s); store(w{f}, {v}) }}; '
HELP='''fn cp(a: ptr<XT>, b: ptr<XT>, d: ref<read, LifetimeDomain>) -> unit { let r = ref_from_ptr(read, b, d); let v = read(r); let w = ref_from_ptr(write, a, d); store(w, v); }
fn st(a: ptr<XT>, v: XT, d: ref<read, LifetimeDomain>) -> unit { let w = ref_from_ptr(write, a, d); store(w, v); }
'''
def prog(T,vals,body,pre=''):
    "n0… を作り、body は out を作る"
    N=len(vals); fr=lambda i:f'let x{i} = loan_exclusive_read(dm) {{ |z| destroy(n{i}, z) }}; let f{i} = erase_slot<{T}>(x{i}); deallocate(h{i}, f{i}); '
    b=body+''.join(fr(i) for i in range(N))+'finalize_domain(dm); out'
    for i in reversed(range(N)): b=f'match try_allocate_one<{T}>() {{ None => {{ '+''.join(fr(j) for j in range(i))+f'finalize_domain(dm); u8(0) }}, Some(g{i}) => {{ let OneBacking {{ allocation: h{i}, raw: y{i} }} = g{i}; let t{i} = into_slot<{T}>(y{i}); let n{i} = loan_read(dm) {{ |s| initialize(t{i}, {vals[i]}, s) }}; {b} }}, }}'
    h=''.join(l+'\n' for l in HELP.replace('XT',T).split('\n') if l and re.search(r'\b'+l.split('(')[0][3:]+r'\(',b))
    return ND+h+f'fn f(c: bool, d: bool) -> u8 {{ let dm = lifetime_domain(); {b} }}\nexport(c) fn go(c: bool, d: bool) -> u8 {{ f(c, d) }}\nfn main() -> unit {{ unit }}\n'
def add(n,ok,t): L.append((n,'良' if ok else '悪',t,n.split()[0]))
KD={'数':('u8','u8(1)','u8(200)',lambda p:f'let v = {R(p)}; {IDX("v")}'),'0でない':('u8','u8(3)','u8(0)',lambda p:f'let v = {R(p)}; u8(10) / v'),'欄':('P','P { a: u8(1), b: u8(2) }','P { a: u8(1), b: u8(200) }',lambda p:f'let v = {R(p,"@b")}; {IDX("v")}'),'欄どうし':('P','P { a: u8(1), b: u8(2) }','P { a: u8(2), b: u8(1) }',lambda p:f'let P {{ a, b }} = {R(p)}; b - a')}
lp=lambda N,s:f'loop (i = u8(0)) {{ if (i >= u8({N})) {{ break unit; }} else {{ unit }}; {s}continue(i + u8(1)); }}; '
for kd,(T,g,b,use) in KD.items():
    O=lambda e:f'let out = {{ {e} }}; '
    for ok in(True,False):
        z=g if ok else b
        for n,s in (('if','if (c) { '+W('n0',z)+'} else { unit }; '),('if 関数',f'if (c) {{ loan_read(dm) {{ |s| st(n0, {z}, s) }}; }} else {{ unit }}; '),('別名',f'let p = if (c) {{ n0 }} else {{ n1 }}; '+W('p',z)),('別名で読む','let p = if (c) { n0 } else { n1 }; '+W('n1',z)+W('p',g) if 0 else 'let p = if (c) { n0 } else { n1 }; '+W('n1',z))):
            add(f'{kd} K0 {n}',ok,prog(T,[g,g],s+O(use('n0' if n!='別名で読む' else 'p'))))
        for K in(1,2,3,5):
            vals=[g]*K+[z]
            for w,st in (('store',lambda i:f'let g{i} = {R(f"n{i+1}")}; '+W(f'n{i}',f'g{i}')),('関数',lambda i:f'loan_read(dm) {{ |s| cp(n{i}, n{i+1}, s) }}; '),('腕',lambda i:f'if (d) {{ loan_read(dm) {{ |s| cp(n{i}, n{i+1}, s) }}; }} else {{ unit }}; '),('欄ごと',lambda i:(f'let g{i} = {R(f"n{i+1}","@b")}; '+W(f'n{i}',f'g{i}','@b')+f'let k{i} = {R(f"n{i+1}","@a")}; '+W(f'n{i}',f'k{i}','@a')) if T=='P' else f'let g{i} = {R(f"n{i+1}")}; '+W(f'n{i}',f'g{i}'))):
                s=''.join(st(i) for i in range(K)); U='let u = { '+use('n0')+' }; '
                add(f'{kd} K{K} {w} 後',ok,prog(T,vals,lp(K,s)+O(use('n0')))); add(f'{kd} K{K} {w} 中',ok,prog(T,vals,lp(K+1,U+s)+O('u8(0)')))
            pv=', '.join(f'p{i} = n{i}' for i in range(K+1)); nx=', '.join([f'p{i+1}' for i in range(K)]+['p0'])
            add(f'{kd} K{K} ptr を運ぶ',ok,prog(T,vals,f'loop ({pv}, i = u8(0)) {{ if (i >= u8({K+1})) {{ break unit; }} else {{ unit }}; let u = {{ {use("p0")} }}; continue({nx}, i + u8(1)); }}; '+O('u8(0)')))
            q=''.join(f'let q{i} = n{i}; ' for i in range(K+1)); sq=''.join(f'let k{i} = q{i+1}; loan_write(q{i}) {{ |w| store(w, k{i}) }}; ' for i in range(K))
            add(f'{kd} K{K} ptr を置く',ok,prog(T,vals,q+lp(K+1,'let u = { '+use('q0')+' }; '+sq)+O('u8(0)'))); add(f'{kd} K{K} ptr を置く 後で書く',ok,prog(T,[g]*(K+1),q+lp(K,sq)+W('q0',z)+O(use(f'n{K}'))))
# リンク：n0 -> n1 -> … の next をずらす。たどった先の seal を添字に
SM='Option<ptr<Node>>::Some(%s)'; NO='Option<ptr<Node>>::None'
def TR(p): return f'loan_read(dm) {{ |s| let r = ref_from_ptr(read, {p}, s); match read(r@next) {{ None => {{ u8(0) }}, Some(q) => {{ let r2 = ref_from_ptr(read, q, s); read(r2@seal) }}, }} }}'
for ok in(True,False):
    z=1 if ok else 200; nd=lambda v,nx:f'Node {{ seal: u8({v}), next: {nx} }}'; U=f'let v = {TR("n0")}; let u = {IDX("v")}; '
    for K in(0,1,2,3,5):
        # n0..nK が hold 役、その next は m=n(K+1)、最後だけ 悪い物 b=n(K+2)
        # 割当ての順のため、先に m と b を置く
        vals=[nd(1,NO),nd(z,NO)]+[nd(1,SM%('n1' if i==K else 'n0')) for i in range(K+1)]
        h=lambda i:f'n{i+2}'; U=f'let v = {TR(h(0))}; let u = {IDX("v")}; '
        if K==0: add('リンク K0 if',ok,prog('Node',[nd(1,NO),nd(z,NO),nd(1,SM%'n0')],'if (c) { '+W('n2',SM%'n1','@next')+'} else { unit }; '+U+'let out = u; ')); add('リンク K0 先の中身',ok,prog('Node',[nd(1,NO),nd(1,NO),nd(1,SM%'n0')],'if (c) { '+W('n0',f'u8({z})','@seal')+'} else { unit }; '+U+'let out = u; ')); continue
        s=''.join(f'let g{i} = {R(h(i+1),"@next")}; '+W(h(i),f'g{i}','@next') for i in range(K)); cp=''.join(f'loan_read(dm) {{ |s| cp({h(i)}, {h(i+1)}, s) }}; ' for i in range(K))
        for w,x in (('store',s),('全部写す',cp)): add(f'リンク K{K} {w} 後',ok,prog('Node',vals,lp(K,x)+U+'let out = u; ')); add(f'リンク K{K} {w} 中',ok,prog('Node',vals,lp(K+1,U+x)+'let out = u8(0); '))
        # 一直線のリスト n(K)->…->n0 をたどる
        ch=[nd(z,NO)]+[nd(1,SM%f'n{i}') for i in range(K)]
        add(f'リンク K{K} たどる',ok,prog('Node',ch,f'let v = loop (p = n{K}, i = u8(0)) {{ let r = {R("p","@seal")}; let x = {R("p","@next")}; match x {{ None => {{ break r; }}, Some(q) => {{ if (i >= u8({K+1})) {{ break r; }} else {{ continue(q, i + u8(1)); }} }}, }} }}; let out = {IDX("v")}; '))
if __name__=='__main__':
    V='-v' in sys.argv
    for k in [a for a in sys.argv[1:] if a[0]!='-']:
        with ThreadPoolExecutor(4) as p: R_=list(p.map(lambda g: run.run(k,g[2]),L))
        dg=collections.defaultdict(list); print('##',k,len(L)); by=collections.defaultdict(collections.Counter)
        for (n,ok,t,kd),(q,lb,g,r) in zip(L,R_):
            f=''; by[kd][ok+('受理' if q==0 else '断る')]+=1
            if ok=='悪' and (q==0 or lb==0): f='誤受理 '+r[:4]
            elif r and r!='動いた': f='!!! '+r[:150]
            elif (q==0)!=(lb==0): f='食い違い'
            elif q not in(0,3) or 'INTERNAL' in g: f=f'異常 {q}'
            if f: dg[f].append(n)
            if V: print(f,ok,n,q,lb,g)
            if q: dg[ok+' '+g].append(n)
        for a,b in by.items(): print('   ',a,dict(b))
        for a,b in sorted(dg.items()): print('  ',a,len(b),b[:60] if '誤' in a else b[:4])
