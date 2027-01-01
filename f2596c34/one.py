import subprocess,sys
sys.path.insert(0,'/home/user/NewLang_Evidence/f2665')
H='''struct Small { a: u8 }
struct Big { a: u64, b: u64, c: u64, d: u64 }
struct Gr { room: Allocation, raw: Storage, tag: u8 }
struct Claim { root: ptr<Small>, room: Allocation, rule: LifetimeDomain, tag: u8 }
sum Cab { Vacant, Sealed(Claim), Also(Claim), }
'''
def use(T,v): return f'let place = into_slot<{T}>(raw); let rule = lifetime_domain(); let root = loan_read(rule) {{ |s| initialize(place, {v}, s) }}; let empty = loan_exclusive_read(rule) {{ |e| destroy(root, e) }}; let back = erase_slot<{T}>(empty); finalize_domain(rule); deallocate(room, back); u8(1)'
BV='Big { a: u64(1), b: u64(2), c: u64(3), d: u64(4) }'; SV='Small { a: u8(1) }'
def al(T,call): return f'export(c) fn go(c: bool, d: bool) -> u8 {{ match try_allocate_one<{T}>() {{ None => {{ u8(0) }}, Some(grant) => {{ {call} }}, }} }}\nfn main() -> unit {{ unit }}\n'
G={}
for D in ('Big','Small'):
    v=BV if D=='Big' else SV
    for T in ('Big','Small'):
        ok='良' if D==T else '悪'
        G[f'{ok} OneBacking 定義{D} 実物{T}']=H+f'fn f(g: OneBacking) -> u8 {{ let OneBacking {{ allocation: room, raw }} = g; {use(D,v)} }}\n'+al(T,'f(grant)')
        G[f'{ok} ばら 定義{D} 実物{T}']=H+f'fn f(room: Allocation, raw: Storage) -> u8 {{ {use(D,v)} }}\n'+al(T,'let OneBacking { allocation, raw } = grant; f(allocation, raw)')
        G[f'{ok} struct 定義{D} 実物{T}']=H+f'fn f(g: Gr) -> u8 {{ let Gr {{ room, raw, tag }} = g; {use(D,v)} }}\n'+al(T,'let OneBacking { allocation, raw } = grant; f(Gr { room: allocation, raw: raw, tag: u8(1) })')
# 直和の変種ごとに結果が違う
MK='let OneBacking { allocation: room, raw } = grant; let place = into_slot<Small>(raw); let rule = lifetime_domain(); let root = loan_read(rule) { |s| initialize(place, Small { a: u8(3) }, s) }; let k = Cab::Sealed(Claim { root: root, room: room, rule: rule, tag: u8(200) }); '
SH='fn shut(c: Claim) -> u8 { let Claim { root, room, rule, tag } = c; let empty = loan_exclusive_read(rule) { |e| destroy(root, e) }; let raw = erase_slot<Small>(empty); finalize_domain(rule); deallocate(room, raw); tag }\n'
TB='let t = Array<u8,4> { u8(1), u8(2), u8(3), u8(4) }; loan_read(t) { |q| read(element(array_span(q), usize(i))) }'
for a,b,c,ok in ((0,9,1,'悪'),(0,1,9,'良'),(9,1,1,'良'),(0,'t',1,'悪')):
    num=lambda x: '{ shut(k) }' if x=='t' else f'{{ let o = shut(k); u8({x}) }}'
    f=f'fn f(c: Cab) -> u8 {{ match c {{ Vacant => {{ u8({a}) }}, Sealed(k) => {num(b)}, Also(g) => {{ let o = shut(g); u8({c}) }}, }} }}\n'
    G[f'{ok} 直和 {a},{b},{c} 分かる変種']=H+SH+f+al('Small',MK+'let i = f(k); '+TB)
    w='fn mk(p: bool) -> Cab { match try_allocate_one<Small>() { None => { Cab::Vacant }, Some(grant) => { '+MK.replace('let k = ','')[:-2]+' }, } }\n'
    G[f'{"悪" if 9 in (a,b) or b=="t" else "良"} 直和 {a},{b},{c} 分からない変種']=H+SH+f+w+'export(c) fn go(c: bool, d: bool) -> u8 { let k = mk(c); let i = f(k); '+TB+' }\nfn main() -> unit { unit }\n'
import run
for k in sys.argv[1:]:
    print('##',k)
    for n,t in G.items():
        q,l,g,r=run.run(k,t); print('!!!' if n[0]=='悪' and (q==0 or l==0) else '   ',n,q,l,g,r[:120])
