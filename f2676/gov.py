"""受け取った ptr と LifetimeDomain の組（#2676）。定義の書き方 × 置き場所 × 呼ぶ側の渡し方。悪い物を受理したら '!!!'。
usage: gov.py NEWLANGC…"""
import sys,collections
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,__file__.rsplit('/',2)[0]+'/f2665' if '/' in __file__ else '../f2665')
import run
H='''struct L { v: u8, w: u8 }
struct K { root: ptr<L>, room: Allocation, rule: LifetimeDomain }
sum B { Vacant, Full(K), }
fn mk(v: u8) -> B { match try_allocate_one<L>() { None => { B::Vacant }, Some(grant) => { let OneBacking { allocation: room, raw } = grant; let place = into_slot<L>(raw); let rule = lifetime_domain(); let root = loan_read(rule) { |s| initialize(place, L { v: v, w: v }, s) }; B::Full(K { root: root, room: room, rule: rule }) }, } }
fn end(c: K) -> u8 { let K { root, room, rule } = c; let v = loan_read(rule) { |s| let r = ref_from_ptr(read, root, s); read(r@v) }; let empty = loan_exclusive_read(rule) { |e| destroy(root, e) }; let back = erase_slot<L>(empty); finalize_domain(rule); deallocate(room, back); v }
fn peek(p: ptr<L>, s: ref<read,LifetimeDomain>) -> u8 { let r = ref_from_ptr(read, p, s); read(r@v) }
'''
RD=lambda p,d: f'loan_read({d}) {{ |s| let r = ref_from_ptr(read, {p}, s); read(r@v) }}'
WR=lambda p,d: f'{{ loan_read({d}) {{ |s| let r = ref_from_ptr(write, {p}, s); store(r@v, u8(3)) }}; u8(1) }}'
CL=lambda p,d: f'loan_read({d}) {{ |s| peek({p}, s) }}'
def enda(x,d=None): return f'let e{x} = loan_exclusive_read({d or "d"+x}) {{ |k| destroy(p{x}, k) }}; let f{x} = erase_slot<L>(e{x}); '
FIN='finalize_domain(da); finalize_domain(db); deallocate(oa, fa); deallocate(ob, fb); '
DONE=enda('a')+enda('b')+FIN
# 使い方：(名前, 本体の前半, 使う組の集合)。組は (ptr, Domain)、道ごと
def two(u):
    R={}
    R['そのまま']=(f'let v = {u("pa","da")}; ','aa')
    R['腕だけ']=(f'let v = if (c) {{ {u("pa","da")} }} else {{ u8(0) }}; ','aa')
    R['後ろの腕だけ']=(f'let v = if (c) {{ u8(0) }} else {{ {u("pa","da")} }}; ','aa')
    R['くり返しの中']=(f'let v = loop (i = u8(0), n = u8(0)) {{ if (i < u8(3)) {{ let x = {u("pa","da")}; continue(i + u8(1), x); }} else {{ break n; }} }}; ','aa')
    R['くり返しの2周目']=(f'let v = loop (i = u8(0), n = u8(0)) {{ if (i < u8(3)) {{ let x = if (i == u8(1)) {{ {u("pa","da")} }} else {{ n }}; continue(i + u8(1), x); }} else {{ break n; }} }}; ','aa')
    R['両腕で別のDomain']=(f'let v = if (c) {{ {u("pa","da")} }} else {{ {u("pa","db")} }}; ','ab')
    R['腕で逆のDomain']=(f'let v = if (c) {{ {u("pa","db")} }} else {{ u8(0) }}; ','b')
    R['くり返しで途中から逆']=(f'let v = loop (i = u8(0), n = u8(0)) {{ if (i < u8(3)) {{ let x = if (i == u8(1)) {{ {u("pa","db")} }} else {{ {u("pa","da")} }}; continue(i + u8(1), x); }} else {{ break n; }} }}; ','ab')
    return R
G={}
U={'読む':RD,'書く':WR,'関数で読む':CL}
BODY=[]
for un,u in U.items():
    for n,(b,need) in two(u).items():
        BODY.append((un+' '+n,b+DONE+'v',need))
# 終え方の誤り。need 'x' は、どう呼んでも悪い
ARM=lambda a,b: f'let v = if (c) {{ {a} }} else {{ {b} }}; '
BODY+=[
 ('片方の腕で先にDomainを終える',f'let v = if (c) {{ finalize_domain(da); u8(1) }} else {{ u8(0) }}; '+DONE+'v','x'),
 ('片方の腕でDomainを終えてから読む',ARM('finalize_domain(da); '+RD('pa','da').replace('loan_read(da)','loan_read(db)')+'', 'u8(0)')+enda('b')+'finalize_domain(db); deallocate(ob, fb); v','x'),
 ('両腕で終える',ARM(DONE+'u8(1)',RD('pa','da').join(['let y = ','; '])+DONE+'y')+'v','aa'),
 ('両腕で終える 順が逆のDomain',ARM(DONE+'u8(1)',enda('a','db')+enda('b','da')+FIN+'u8(0)')+'v','ab'),
 ('片方の腕でbを先に終える',ARM(enda('b')+enda('a')+FIN+'u8(1)',enda('a')+'finalize_domain(da); deallocate(oa, fa); '+enda('b')+'finalize_domain(db); deallocate(ob, fb); u8(0)')+'v','aa'),
 ('腕で終えた後に読む',ARM(enda('a')+RD('pa','da').join(['let y = ','; '])+enda('b')+FIN+'y',DONE+'u8(0)')+'v','x'),
 ('片方の腕でAllocationを取り違える',ARM(DONE+'u8(1)',enda('a')+enda('b')+'finalize_domain(da); finalize_domain(db); deallocate(ob, fa); deallocate(oa, fb); u8(0)')+'v','o'),
 ('片方の腕で a を終え忘れ',ARM(DONE+'u8(1)',enda('b')+'finalize_domain(db); deallocate(ob, fb); u8(0)')+'v','x'),
 ('詰め直し',ARM(enda('a')+'let pz = loan_read(da) { |s| initialize(ea, L { v: u8(7), w: u8(1) }, s) }; u8(1)','u8(0)').replace('let fa = erase_slot<L>(ea); ','')+DONE+'v','x'),
]
PAR='pa: ptr<L>, oa: Allocation, da: LifetimeDomain, pb: ptr<L>, ob: Allocation, db: LifetimeDomain, c: bool'
CALL={'正しく':('ra, oa, da, rb, ob, db',{'aa'}),'Domainが逆':('ra, oa, db, rb, ob, da',{'b'}),'ptrが逆':('rb, oa, da, ra, ob, db',set()),'Allocationが逆':('ra, ob, da, rb, oa, db',set())}
def prog(f,args,cond):
    return H+f'fn use({PAR}) -> u8 {{ {f} }}\nexport(c) fn go(c: bool, d: bool) -> u8 {{ match mk(u8(1)) {{ Vacant => {{ u8(0) }}, Full(a) => {{ match mk(u8(2)) {{ Vacant => {{ end(a) }}, Full(b) => {{ let K {{ root: ra, room: oa, rule: da }} = a; let K {{ root: rb, room: ob, rule: db }} = b; use({args}, {cond}) }}, }} }}, }} }}\nfn main() -> unit {{ unit }}\n'
for n,f,need in BODY:
    for cn,(args,ok) in CALL.items():
        for cond in ('c','true','false'):
            good=need=='aa' and cn=='正しく'
            # DONE は da で pa を終えるので、逆に渡すと必ず悪い
            lab='良' if good else '悪'
            if cn=='正しく' and cond!='c' and need in('ab','b','x','o'): lab='？'   # 来ない腕だけが悪いことがある
            G[f'{n} / {cn} / {cond}']=(lab,prog(f,args,cond))
if __name__=='__main__':
    for k in sys.argv[1:]:
        with ThreadPoolExecutor(6) as p: R=list(p.map(lambda g: run.run(k,g[1]),G.values()))
        c=collections.Counter(); dg=collections.Counter(); print('##',k)
        for (n,(lab,t)),(q,l,g,r) in zip(G.items(),R):
            c[lab+('受理' if q==0 else '断る')]+=1
            if q: dg[lab+' '+g]+=1
            f='!!! 誤受理' if lab=='悪' and (q==0 or l==0) else '!!! '+r[:80] if r and r!='動いた' else '食い違い' if (q==0)!=(l==0) else '？を受理' if lab=='？' and q==0 else ''
            if f: print(f,n,q,l,g)
            if q and lab=='良' : c['良を断る '+g]+=1
        print(dict(c)); print(dg.most_common(12))
