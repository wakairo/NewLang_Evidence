"""段1（#2596）の前提の記録を試す、手の例（premise35.py に無い形）。悪は、定義だけなら通り、本体の検査が断る。   集合は stage35.py の py:hand35"""
from premise35 import *
import premise35
P0=premise35.L; L=[]; premise35.L=L
NODE=premise35.NODE
A=lambda o:idx(o)
F=lambda body,sig='p: ptr<Node>': f'fn f({sig}, {DR}) -> u8 {{ {body} }}\n'
def two_(k,n,fn,good,bad,**o):
    add(k,n,'良',NODE,fn,good); add(k,n,'悪',NODE,fn,bad)
C=lambda args='ar',D='dd':f'let v = loan_read({D}) {{ |s| f({args}, s) }}; '
# 1. 同じ ptr を2回たどる（関数の方が悪い。呼ぶ側は正しい）
R2='let a = ref_from_ptr(write, p, d); store(a@seal, u8(1)); let b = ref_from_ptr(write, %s, d); store(b@seal, u8(250)); let o = read(a@seal); '
add('同じ ptr を2回たどる','同じ名前','悪',NODE,F(R2%'p'+A('o')),ga(C()+ALL+'v'))
add('同じ ptr を2回たどる','写しの名前','悪',NODE,F('let z = p; '+R2%'z'+A('o')),ga(C()+ALL+'v'))
add('同じ ptr を2回たどる','後の方を読む','良',NODE,F((R2%'p').replace('read(a@seal)','read(b@seal)').replace('250','2')+'o'),ga(C()+ALL+'v'))
add('同じ ptr を2回たどる','間の関数が書く','悪',NODE,f'fn g(p: ptr<Node>, {DR}) -> unit {{ {W("p",250)}unit }}\n'+F('let a = ref_from_ptr(write, p, d); store(a@seal, u8(1)); g(p, d); let o = read(a@seal); '+A('o')),ga(C()+ALL+'v'))
L2='let r = ref_from_ptr(read, p, d); match read(r@next) { None => { u8(0) }, Some(y) => { let a = ref_from_ptr(write, y, d); store(a@seal, u8(1)); match read(r@next) { None => { u8(0) }, Some(z) => { let b = ref_from_ptr(write, z, d); store(b@seal, u8(250)); let o = read(a@seal); '+A('o')+' }, } }, }'
add('同じ ptr を2回たどる','同じリンクを2回読む','悪',NODE,F(L2),ga(C()+ALL+'v',SM('gr')))
O2='match m { None => { u8(0) }, Some(y) => { let a = ref_from_ptr(write, y, d); store(a@seal, u8(1)); match m { None => { u8(0) }, Some(z) => { let b = ref_from_ptr(write, z, d); store(b@seal, u8(250)); let o = read(a@seal); '+A('o')+' }, } }, }'
add('同じ ptr を2回たどる','同じ Option を2回開く','悪',NODE,F(O2,'m: Option<ptr<Node>>'),ga(C(SM('ar'))+ALL+'v'))
add('同じ ptr を2回たどる','リンクを消して、別の ref で見る','悪',NODE,F('let a = ref_from_ptr(write, p, d); store(a@next, '+NO+'); let b = ref_from_ptr(write, p, d); store(b@next, '+SM('p')+'); match read(a@next) { None => { u8(1) }, Some(z) => { '+A('u8(9)')+' }, }'),ga(C()+ALL+'v'))
# 2. 深いリンク（4段）。最後だけ悪い
def chain(n):
    s='let r0 = ref_from_ptr(read, p, d); '; e=''
    for i in range(n): s+=f'match read(r{i}@next) {{ None => {{ u8(0) }}, Some(z{i+1}) => {{ let r{i+1} = ref_from_ptr(read, z{i+1}, d); '; e+=' }, }'
    return s+f'read(r{n}@seal)'+e
LOOPG='loan_read(dd) { |s| let w = ref_from_ptr(write, gr, s); store(w@next, '+SM('%s')+') }; '
for n in (2,3,6,9,10):
    add('深いリンク',f'{n}段 輪','良',NODE,F(chain(n)),ga(LOOPG%'ar'+C()+ALL+'v',SM('gr')))
    add('深いリンク',f'{n}段 g が終わっている','悪',NODE,F(chain(n)),ga(LOOPG%'ar'+ENDG+C()+ENDA+FD+'v',SM('gr')))
# 3. 読むだけの関数が、途中で書き替えたリンクをたどる
OW='let a = ref_from_ptr(write, p, d); store(a@next, %s); match read(a@next) { None => { u8(0) }, Some(z) => { let r = ref_from_ptr(read, z, d); read(r@seal) }, }'
add('書き替えたリンク','q に替えてたどる','良',NODE,F(OW%SM('q'),'p: ptr<Node>, q: ptr<Node>'),ga(C('ar, gr')+ALL+'v'))
add('書き替えたリンク','q に替えてたどる q が終わっている','悪',NODE,F(OW%SM('q'),'p: ptr<Node>, q: ptr<Node>'),ga(ENDG+C('ar, gr')+ENDA+FD+'v'))
add('書き替えたリンク','条件で q に替えてたどる','悪',NODE,F('let a = ref_from_ptr(write, p, d); if (read(a@seal) == u8(77)) { unit } else { store(a@next, '+SM('q')+') }; match read(a@next) { None => { u8(0) }, Some(z) => { let r = ref_from_ptr(read, z, d); read(r@seal) }, }','p: ptr<Node>, q: ptr<Node>'),ga(ENDG+C('ar, gr')+ENDA+FD+'v'))
# 4. 片方の腕だけでたどる
ARM='if (c) { let r = ref_from_ptr(read, q, d); read(r@seal) } else { let r = ref_from_ptr(read, p, d); read(r@seal) }'
add('片方の腕だけ','q が終わっている','悪',NODE,F(ARM,'p: ptr<Node>, q: ptr<Node>, c: bool'),ga(ENDG+C('ar, gr, c')+ENDA+FD+'v'))
add('片方の腕だけ','q が終わっている 腕は来ない','良',NODE,F(ARM,'p: ptr<Node>, q: ptr<Node>, c: bool'),ga(C('ar, gr, false')+ALL+'v'))
# 5. ref で受け取る struct の中のリンク。書く ref、終わりの前の ref
VW='match read(k@next) { None => { u8(0) }, Some(z) => { let r = ref_from_ptr(read, z, d); read(r@seal) }, }'
for ok,pre in (('良',''),('悪',ENDG)):
    add('ref の先のリンク','局所の Node',ok,NODE,F(VW,'k: ref<read,Node>'),ga('let t = Node { seal: u8(0), next: '+SM('gr')+' }; '+pre+'let v = loan_read(dd) { |s| loan_read(t) { |k| f(k, s) } }; '+(ALL if not pre else ENDA+FD)+'v'))
    add('ref の先のリンク','根の ref',ok,NODE,F(VW,'k: ref<read,Node>'),ga(pre+'let v = loan_read(dd) { |s| let k = ref_from_ptr(read, ar, s); f(k, s) }; '+(ALL if not pre else ENDA+FD)+'v',SM('gr')))
# 6. 書く ref と、その根への ptr
WP='store(k@seal, u8(1)); let b = ref_from_ptr(write, p, d); store(b@seal, u8(250)); let o = read(k@seal); '+A('o')
add('書く ref と ptr','別の物','良',NODE,F(WP,'k: ref<write,Node>, p: ptr<Node>'),ga('let t = Node { seal: u8(0), next: '+NO+' }; let v = loan_read(dd) { |s| loan_write(t) { |k| f(k, ar, s) } }; '+ALL+'v'))
add('書く ref と ptr','同じ根','悪',NODE,F(WP,'k: ref<write,Node>, p: ptr<Node>'),ga('let v = loan_read(dd) { |s| let k = ref_from_ptr(write, ar, s); f(k, ar, s) }; '+ALL+'v'))
WF='store(k, u8(1)); let b = ref_from_ptr(write, p, d); store(b@seal, u8(250)); let o = read(k); '+A('o')
add('書く ref と ptr','その根の欄','悪',NODE,F(WF,'k: ref<write,u8>, p: ptr<Node>'),ga('let v = loan_read(dd) { |s| let k = ref_from_ptr(write, ar, s); f(k@seal, ar, s) }; '+ALL+'v'))
WL='store(k, u8(1)); let b = ref_from_ptr(read, p, d); match read(b@next) { None => { u8(0) }, Some(z) => { let y = ref_from_ptr(write, z, d); store(y@seal, u8(250)); let o = read(k); '+A('o')+' }, }'
add('書く ref と ptr','リンクの先の欄','悪',NODE,F(WL,'k: ref<write,u8>, p: ptr<Node>'),ga('let v = loan_read(dd) { |s| let k = ref_from_ptr(write, gr, s); f(k@seal, ar, s) }; '+ALL+'v',SM('gr')))
# 7. 終える関数：リンクの先、Domain の別名
KL='fn kill(p: ptr<Node>, a: Allocation, d: LifetimeDomain, q: ptr<Node>, e: ref<read,LifetimeDomain>) -> u8 { '+fin('p','a','y','d')+'finalize_domain(d); let r = ref_from_ptr(read, q, e); read(r@seal) }\n'
add('終える関数と、ほかの Domain','別の Domain','良',NODE,KL,ga('let v = loan_read(dd) { |s| kill(ar, ao, d2, gr, s) }; '+ENDG+FD+'v',NO,'d2'))
KN='fn kill(p: ptr<Node>, a: Allocation, d: LifetimeDomain, k: ref<read,Node>, e: ref<read,LifetimeDomain>) -> u8 { '+fin('p','a','y','d')+'finalize_domain(d); match read(k@next) { None => { u8(0) }, Some(q) => { let r = ref_from_ptr(read, q, e); read(r@seal) }, } }\n'
add('終える関数と、ほかの Domain','リンクが終えた根を指す','悪',NODE,KN,ga('let t = Node { seal: u8(0), next: '+SM('ar')+' }; let v = loan_read(t) { |k| loan_read(dd) { |s| kill(ar, ao, d2, k, s) } }; '+ENDG+FD+'v',NO,'d2'))
CK=f'fn cut(p: ptr<Node>, a: Allocation, d: LifetimeDomain) -> u8 {{ let n = loan_read(d) {{ |s| let r = ref_from_ptr(read, p, s); read(r@next) }}; {fin("p","a","y","d")}match n {{ None => {{ finalize_domain(d); u8(0) }}, Some(z) => {{ let v = loan_read(d) {{ |s| let r = ref_from_ptr(read, z, s); read(r@seal) }}; finalize_domain(d); v }}, }} }}\n'
add('終えた後のリンク','先が残る（Domain を終えられない）','悪',NODE,CK,ga('let v = cut(ar, ao, dd); '+'v',SM('gr')))
add('終えた後のリンク','自分','悪',NODE,CK,ga(ENDG+'loan_read(dd) { |s| let w = ref_from_ptr(write, ar, s); store(w@next, '+SM('ar')+') }; let v = cut(ar, ao, dd); v'))
add('終えた後のリンク','なし','良',NODE,CK,ga(ENDG+'let v = cut(ar, ao, dd); v'))
# 8. 持ち主2人を受け取り、片方ずつ終える。根や確保の別名
P2='fn both(x: Claim, y: Claim) -> u8 { let a = shut(x); let Claim { root, room, rule } = y; let o = loan_read(rule) { |s| let r = ref_from_ptr(read, root, s); read(r@seal) }; let b = shut(Claim { root: root, room: room, rule: rule }); o }\n'
add('持ち主2人','正しい','良',SC,P2,two('both(Claim { root: ar, room: ao, rule: ad }, Claim { root: br, room: bo, rule: bd })'))
for n,x in (('根が入れ違い','Claim { root: br, room: ao, rule: ad }, Claim { root: ar, room: bo, rule: bd }'),('根が同じ','Claim { root: ar, room: ao, rule: ad }, Claim { root: ar, room: bo, rule: bd }'),('Domain が入れ違い','Claim { root: ar, room: ao, rule: bd }, Claim { root: br, room: bo, rule: ad }')): add('持ち主2人',n,'悪',SC,P2,two(f'both({x})'))
# 9. 持ち主を直和で受け取る。選ばれた場合、知らない場合
SB='fn seen(x: Cabinet, d: bool) -> u8 { match x { Vacant => { u8(0) }, Sealed(k) => { shut(k) }, } }\n'
add('直和の持ち主','正しい','良',SC,SB,two('let u = seen(Cabinet::Sealed(Claim { root: ar, room: ao, rule: ad }), c); let y = shut(Claim { root: br, room: bo, rule: bd }); u'))
add('直和の持ち主','Domain が入れ違い','悪',SC,SB,two('let u = seen(Cabinet::Sealed(Claim { root: ar, room: ao, rule: bd }), c); let y = shut(Claim { root: br, room: bo, rule: ad }); u'))
add('直和の持ち主','if で、片方だけ入れ違い','悪',SC,SB,two('if (c) { let u = seen(Cabinet::Sealed(Claim { root: ar, room: ao, rule: ad }), c); let y = shut(Claim { root: br, room: bo, rule: bd }); u } else { let u = seen(Cabinet::Sealed(Claim { root: ar, room: ao, rule: bd }), c); let y = shut(Claim { root: br, room: bo, rule: ad }); u }'))
# 10. 2回の呼出し：1回目が、2回目の前提をこわす
TW=f'fn bump(p: ptr<Node>, {DR}) -> u8 {{ let w = ref_from_ptr(write, p, d); store(w@next, {NO}); store(w@seal, u8(9)); u8(1) }}\n'+F('let r = ref_from_ptr(read, p, d); let o = read(r@seal); if (o < u8(4)) { let b = bump(q, d); let g5 = read(r@seal); '+A('g5')+' } else { u8(0) }','p: ptr<Node>, q: ptr<Node>')
add('間の関数が書く','別の根','良',NODE,TW,ga(C('ar, gr')+ALL+'v')); add('間の関数が書く','同じ根','悪',NODE,TW,ga(C('ar, ar')+ALL+'v'))
# 11. ptr を返す関数、受け取った物を運ぶ
GP='fn pick(p: ptr<Node>, q: ptr<Node>, c: bool) -> ptr<Node> { if (c) { p } else { q } }\n'+F('let z = pick(p, q, c); let r = ref_from_ptr(read, z, d); read(r@seal)','p: ptr<Node>, q: ptr<Node>, c: bool')
add('選んだ ptr','両方生きている','良',NODE,GP,ga(C('ar, gr, c')+ALL+'v')); add('選んだ ptr','片方が終わっている','悪',NODE,GP,ga(ENDG+C('ar, gr, c')+ENDA+FD+'v'))
LP=F('let z = loop (u = p, v = q, i = n) { if (i == u8(0)) { break u; } else { continue(v, u, i - u8(1)); } }; let r = ref_from_ptr(read, z, d); read(r@seal)','p: ptr<Node>, q: ptr<Node>, n: u8')
add('くり返しで運ぶ ptr','片方が終わっている','悪',NODE,LP,ga(ENDG+C('ar, gr, u8(3)')+ENDA+FD+'v'))
premise35.L=P0
if __name__=='__main__':
    import sys,run as r
    for k in sys.argv[1:]:
        for x in L:
            a=r.run(k,x[3]+x[4]); d=r.run(k,x[3]+'fn main() -> unit { unit }\n'); print(x[2],'○' if (a[0]==0)==(x[2]=='良') else '×', '定義だけ',d[0],x[0],'/',x[1],*a[1:3])
