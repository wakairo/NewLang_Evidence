"""持ち主を終える関数が、終える前に要る前提を、要約が落とすか（#2596、試作2）。悪い呼び方は全部、mainが断る。"""
import subprocess,sys
import os; D=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[D,D+'/../f2665']
from concurrent.futures import ThreadPoolExecutor
import run,one
H='''struct Small { a: u8 }
struct Node { next: Option<ptr<Node>>, a: u8 }
struct C { root: ptr<Small>, room: Allocation, rule: LifetimeDomain, tag: u8 }
struct N { root: ptr<Node>, room: Allocation, rule: LifetimeDomain }
fn mk(v: u8) -> Cab { match try_allocate_one<Small>() { None => { Cab::Vacant }, Some(grant) => { let OneBacking { allocation: room, raw } = grant; let place = into_slot<Small>(raw); let rule = lifetime_domain(); let root = loan_read(rule) { |s| initialize(place, Small { a: v }, s) }; Cab::Full(C { root: root, room: room, rule: rule, tag: v }) }, } }
sum Cab { Vacant, Full(C), }
fn end(c: C) -> u8 { let C { root, room, rule, tag } = c; let empty = loan_exclusive_read(rule) { |e| destroy(root, e) }; let back = erase_slot<Small>(empty); finalize_domain(rule); deallocate(room, back); tag }
'''
OP='let C { root: ar, room: ao, rule: ad, tag: at } = a; let C { root: br, room: bo, rule: bd, tag: bt } = b; '
def fin(r,d1,d2,o,x): return f'let {x}1 = loan_exclusive_read({d1}) {{ |e| destroy({r}, e) }}; let {x}2 = erase_slot<Small>({x}1); '
E1=lambda ra='ar',rb='br',da='ad',db='bd',oa='ao',ob='bo': fin(ra,da,0,0,'x')+fin(rb,db,0,0,'y')+f'finalize_domain(ad); finalize_domain(bd); deallocate({oa}, x2); deallocate({ob}, y2); '
TWO={
 '良 そのまま':OP+E1()+'u8(0)',
 '悪 読む時のDomainが逆':OP+'let v = loan_read(bd) { |s| let r = ref_from_ptr(read, ar, s); read(r@a) }; '+E1()+'v',
 '悪 書く時のDomainが逆':OP+'loan_read(bd) { |s| let r = ref_from_ptr(write, ar, s); store(r@a, u8(1)) }; '+E1()+'u8(0)',
 '悪 終える時のDomainが逆':OP+E1(da='bd',db='ad')+'u8(0)',
 '悪 Allocationが逆':OP+E1(oa='bo',ob='ao')+'u8(0)',
 '悪 同じ根を2度':OP+E1(rb='ar')+'u8(0)',
 '悪 終えた後に読む':OP+fin('ar','ad',0,0,'x')+'let v = loan_read(ad) { |s| let r = ref_from_ptr(read, ar, s); read(r@a) }; '+fin('br','bd',0,0,'y')+'finalize_domain(ad); finalize_domain(bd); deallocate(ao, x2); deallocate(bo, y2); v',
 '悪 Domainを先に終える':OP+'let x1 = loan_exclusive_read(ad) { |e| destroy(ar, e) }; let x2 = erase_slot<Small>(x1); finalize_domain(bd); let y1 = loan_exclusive_read(ad) { |e| destroy(br, e) }; let y2 = erase_slot<Small>(y1); finalize_domain(ad); deallocate(ao, x2); deallocate(bo, y2); u8(0)',
}
TB='let t = Array<u8,4> { u8(1), u8(2), u8(3), u8(4) }; '
G={}
for n,b in TWO.items():
    G['2人 '+n]=(n[0],H+f'fn f(a: C, b: C) -> u8 {{ {b} }}\nexport(c) fn go(c: bool, d: bool) -> u8 {{ match mk(u8(1)) {{ Vacant => {{ u8(0) }}, Full(a) => {{ match mk(u8(2)) {{ Vacant => {{ end(a) }}, Full(b) => {{ f(a, b) }}, }} }}, }} }}\nfn main() -> unit {{ unit }}\n')
ONE={
 '良 印を守って使う':'let C { root, room, rule, tag } = a; let i = if (tag < u8(4)) { tag } else { u8(0) }; '+TB+'let v = loan_read(t) { |q| read(element(array_span(q), usize(i))) }; ',
 '悪 印を番号に使う':'let C { root, room, rule, tag } = a; '+TB+'let v = loan_read(t) { |q| read(element(array_span(q), usize(tag))) }; ',
 '悪 中身を番号に使う':'let C { root, room, rule, tag } = a; '+TB+'let i = loan_read(rule) { |s| let r = ref_from_ptr(read, root, s); read(r@a) }; let v = loan_read(t) { |q| read(element(array_span(q), usize(i))) }; ',
 '悪 印を足す':'let C { root, room, rule, tag } = a; let v = tag + u8(1); ',
 '悪 印で割る':'let C { root, room, rule, tag } = a; let v = u8(9) / tag; ',
}
FI='let empty = loan_exclusive_read(rule) { |e| destroy(root, e) }; let back = erase_slot<Small>(empty); finalize_domain(rule); deallocate(room, back); v'
for n,b in ONE.items():
    G['数 '+n]=(n[0],H+f'fn f(a: C) -> u8 {{ {b}{FI} }}\nexport(c) fn go(c: bool, d: bool) -> u8 {{ match mk(u8({0 if "割る" in n else 255})) {{ Vacant => {{ u8(0) }}, Full(a) => {{ f(a) }}, }} }}\nfn main() -> unit {{ unit }}\n')
# ほかの引数：span、数
for n,g,ok in (('長さの外','read(element(s, usize(5)))','悪'),('番号 i','read(element(s, i))','悪'),('守る','if (i < len(s)) { read(element(s, i)) } else { u8(0) }','良')):
    G['span '+n]=(ok,H+f'fn f(a: C, s: span<read,u8>, i: usize) -> u8 {{ let C {{ root, room, rule, tag }} = a; let v = {{ {g} }}; {FI} }}\nexport(c) fn go(c: bool, d: bool) -> u8 {{ match mk(u8(1)) {{ Vacant => {{ u8(0) }}, Full(a) => {{ {TB}loan_read(t) {{ |q| f(a, array_span(q), usize(4)) }} }}, }} }}\nfn main() -> unit {{ unit }}\n')
for n,t in one.G.items(): G['配置・直和 '+n[2:]]=(n[0],t)
if __name__=='__main__':
    ks=sys.argv[1:]
    for k in ks:
        bad=0; print('##',k)
        with ThreadPoolExecutor(4) as p: R=list(p.map(lambda n: run.run(k,G[n][1]),G))
        for n,(q,l,g,r) in zip(G,R):
            b=G[n][0]=='悪' and (q==0 or l==0); bad+=b; print('!!!' if b else '   ',G[n][0],n,q,l,g,r[:100])
        print('誤受理',bad)
