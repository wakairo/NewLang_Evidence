"""要約だけで済むという理由（#2596、Mの三分類の表1）への反例と、「中身を変えていない」の印の負例。
各組: (行, 名前, 期待, 本文)。悪い方の要約の読み方をすると通ってしまう負例と、同じ形の安全な対照。
python3 told33.py newlangc…"""
import sys,os,collections
from concurrent.futures import ThreadPoolExecutor
import run
from chosen import OWN,HEAP,COMMON,end,peek
ARR='Array<u8,4> { u8(1), u8(2), u8(3), u8(4) }'
def idx(x): return f'let t = {ARR}; loan_read(t) {{ |q| read(element(array_span(q), usize({x}))) }}'
L=[]
# TOLD_ARM=1: 選ぶ関数を、p が真の腕だけにする。合流が無いので、今のmainで印が正しいかを見られる
ARM='TOLD_ARM' in os.environ
def sel(a,b): return '{ '+a+' }' if ARM else 'if (p) { '+a+' } else { '+b+' }'
SAFE=lambda o: f'if ({o} < u8(4)) {{ {idx(o)} }} else {{ u8(0) }}'
def add(row,name,ok,dec,body,more=''):
    L.append((row,name,ok,dec+(COMMON if 'struct Claim' in dec else '')+more+f'export(c) fn go(c: bool, d: bool) -> u8 {{ {body} }}\nfn main() -> unit {{ unit }}\n'))
def two(body,A='a',B='b',va=2,vb=3): return f'match open(u8({va})) {{ Vacant => {{ u8(0) }}, Sealed({A}) => {{ match open(u8({vb})) {{ Vacant => {{ shut({A}) }}, Sealed({B}) => {{ {body} }}, }} }}, }}'
def one(body,va=2): return f'match open(u8({va})) {{ Vacant => {{ u8(0) }}, Sealed(a) => {{ {body} }}, }}'
# ---- 行1: 持ち主を受け取り、返す。「中身を変えていない」
def ch(act_a,act_b='',ra='a',rb='b'): return 'fn choose(a: Claim, b: Claim, p: bool) -> Claim { '+sel(f'let x = shut(b); {act_a} {ra}',f'let y = shut(a); {act_b} {rb}')+' }\n'
OPA='let Claim { root, room, rule } = a; '; MK='Claim { root: root, room: room, rule: rule }'
WR=lambda v: f'loan_read(rule) {{ |s| let r = ref_from_ptr(write, root, s); store(r@seal, u8({v})) }}; '
RP=lambda v: f'let old = loan_read(rule) {{ |s| let r = ref_from_ptr(write, root, s); replace(r, Letter {{ seal: u8({v}) }}) }}; '
USE='let k = choose(a, b, c); let o = shut(k); '
add(1,'own 変えない',  '良',OWN,two(USE+idx('o')),ch(''))
for nm,act in (('欄へ書く',WR(200)),('丸ごと替える',RP(200))):
    add(1,'own '+nm,'悪',OWN,two(USE+idx('o')),ch(OPA+act,ra=MK))
    add(1,'own '+nm+' 範囲の中','良',OWN,two(USE+idx('o')),ch(OPA+act.replace('200','1'),ra=MK))
add(1,'own 終えて同じ場所に作り直す','悪',OWN,two(USE+idx('o')),ch(OPA+'let e = loan_exclusive_read(rule) { |x1| destroy(root, x1) }; let root2 = loan_read(rule) { |s| initialize(e, Letter { seal: u8(200) }, s) };',ra='Claim { root: root2, room: room, rule: rule }'))
add(1,'own 補助関数の中で書く','悪',OWN,two(USE+idx('o')),'fn poke(c: Claim) -> Claim { let Claim { root, room, rule } = c; '+WR(200)+MK+' }\n'+ch('',ra='poke(a)'))
add(1,'own 1つだけ受け取り変えて返す','悪',OWN,one('let k = poke(a); let o = shut(k); '+idx('o')),'fn poke(c: Claim) -> Claim { let Claim { root, room, rule } = c; '+WR(200)+MK+' }\n')
add(1,'own 1つだけ受け取り変えずに返す','良',OWN,one('let k = poke(a); let o = shut(k); '+idx('o')),'fn poke(c: Claim) -> Claim { c }\n')
add(1,'own 両方閉じて新しい物','悪',OWN,two('let k = fresh(a, b); let o = close(k); '+idx('o')),'fn fresh(a: Claim, b: Claim) -> Cabinet { let x = shut(a); let y = shut(b); open(u8(200)) }\n')
HU='let k = choose(a, b, c); let Claim { data: kh, tag: kt } = k; '
OPH='let Claim { data, tag } = a; '
def hread(e,n='let o = '): return n+'loan_read(kh) { |h| let s = array_span(h); '+e+' }; release_heap(kh); '
add(1,'heap 印を変えない','良',HEAP,two(HU+'release_heap(kh); '+idx('kt')),ch(''))
add(1,'heap 印を変える','悪',HEAP,two(HU+'release_heap(kh); '+idx('kt')),ch(OPH,ra='Claim { data: data, tag: u8(200) }'))
add(1,'heap 印と長さの対応を変える','悪',HEAP,two(HU+hread('if (usize(0) < usize(kt)) { read(element(s, usize(kt) - usize(1))) } else { u8(0) }')+' o'),ch(OPH,ra='Claim { data: data, tag: u8(200) }'))
add(1,'heap 長さが短い物に替える','悪',HEAP,two(HU+hread('read(element(s, usize(1)))')+' o'),'fn choose(a: Claim, b: Claim, p: bool) -> Claim { let Claim { data: ad, tag: at } = a; match try_heap_array<u8>(usize(1)) { None => { Claim { data: ad, tag: at }; }, Some(n) => { let y = shut(b); release_heap(ad); Claim { data: n, tag: at } }, } }\n'.replace('Claim { data: ad, tag: at };','let y = shut(b); Claim { data: ad, tag: at }'))
SETZ=lambda w,i,v: f'loan_write({w}) {{ |h| let s = array_span(h); if (usize({i}) < len(s)) {{ store(element(s, usize({i})), u8({v})) }} else {{ unit }} }}; '
add(1,'heap 要素を変えない','良',HEAP,two('let Claim { data: p1, tag: p2 } = a; '+SETZ('p1',0,1)+'let a1 = Claim { data: p1, tag: p2 }; let k = choose(a1, b, c); let Claim { data: kh, tag: kt } = k; '+hread('if (usize(0) < len(s)) { read(element(s, usize(0))) } else { u8(0) }')+' if (o < u8(4)) { '+idx('o')+' } else { u8(0) }'),ch(''))
add(1,'heap 要素を変える','悪',HEAP,two('let Claim { data: p1, tag: p2 } = a; '+SETZ('p1',0,1)+'let a1 = Claim { data: p1, tag: p2 }; let k = choose(a1, b, c); let Claim { data: kh, tag: kt } = k; '+hread('read(element(s, usize(0)))')+idx('o')),ch(OPH+SETZ('data',0,200),ra='Claim { data: data, tag: tag }'))
# ---- 行1の続き: 受け取った持ち主の中のリンクから、呼ぶ側に残る根へ書く。持ち主の欄にも、中身の印にも出ない
NODE='struct Node { seal: u8, next: Option<ptr<Node>> }\nstruct Half { root: ptr<Node>, room: Allocation }\n'
def mk(x,v,nx='Option<ptr<Node>>::None'): return f'let OneBacking {{ allocation: {x}o, raw: {x}w }} = {x}g; let {x}p = into_slot<Node>({x}w); let {x}r = loan_read(dd) {{ |s| initialize({x}p, Node {{ seal: u8({v}), next: {nx} }}, s) }}; '
def fin(R,O,n): return f'let e{n} = loan_exclusive_read(dd) {{ |e| destroy({R}, e) }}; let w{n} = erase_slot<Node>(e{n}); deallocate({O}, w{n}); '
def ga(body,nx='Option<ptr<Node>>::Some(gr)'): return f'let dd = lifetime_domain(); match try_allocate_one<Node>() {{ None => {{ finalize_domain(dd); u8(0) }}, Some(gg) => {{ {mk("g",1)} match try_allocate_one<Node>() {{ None => {{ {fin("gr","go","z")} finalize_domain(dd); u8(0) }}, Some(ag) => {{ {mk("a",2,nx)} {body} }}, }} }}, }}'
VIA='let r = ref_from_ptr(read, root, d); match read(r@next) { None => { unit }, Some(z) => { let w = ref_from_ptr(write, z, d); store(w@seal, u8(250)) }, }; '
pkg='fn pass2(h: Half, d: ref<read,LifetimeDomain>) -> Half { let Half { root, room } = h; %s Half { root: root, room: room } }\n'
B1='let h = Half { root: ar, room: ao }; let k = loan_read(dd) { |s| pass2(h, s) }; let Half { root: kr, room: ko } = k; let o = loan_read(dd) { |s| let r = ref_from_ptr(read, gr, s); read(r@seal) }; '+fin('kr','ko','k')+fin('gr','go','g')+'finalize_domain(dd); '
NOD=NODE+'#'
def addn(row,name,ok,body,more): L.append((row,name,ok,NODE+more+f'export(c) fn go(c: bool, d: bool) -> u8 {{ {body} }}\nfn main() -> unit {{ unit }}\n'))
addn(1,'リンクの先に書かない','良',ga(B1+idx('o')),pkg%'')
addn(1,'リンクの先（呼ぶ側の根）に書く','悪',ga(B1+idx('o')),pkg%VIA)
PV='fn poke(p: ptr<Node>, d: ref<read,LifetimeDomain>) -> unit { %s }\n'
B3='loan_read(dd) { |s| poke(ar, s) }; let o = loan_read(dd) { |s| let r = ref_from_ptr(read, gr, s); read(r@seal) }; '+fin('ar','ao','k')+fin('gr','go','g')+'finalize_domain(dd); '
# ---- 行1の続き: Domainを外で共有する持ち主。実行時の条件でも今のmainで通るので、負例に力がある
NONE='Option<ptr<Node>>::None'
def half(pre,more='',ret='if (p) { a } else { b }',extra=''): return 'struct Two { x: ptr<Node>, xo: Allocation, y: ptr<Node>, yo: Allocation }\n'+extra+'fn choose(a: ptr<Node>, ao: Allocation, b: ptr<Node>, bo: Allocation, p: bool, d: ref<read,LifetimeDomain>) -> Two { '+pre+' '+sel('Two { x: a, xo: ao, y: b, yo: bo }','Two { x: b, xo: bo, y: a, yo: ao }')+' }\n'
H1=lambda rd: ga('let k = loan_read(dd) { |s| choose(gr, go, ar, ao, c, s) }; let Two { x, xo, y, yo } = k; let o = loan_read(dd) { |s| let r = ref_from_ptr(read, x, s); read(r@seal) }; '+fin('x','xo','k')+fin('y','yo','g')+'finalize_domain(dd); '+rd,nx=NONE)
W2=lambda q,v: f'let w = ref_from_ptr(write, {q}, d); store(w@seal, u8({v})); '
addn(1,'共有 変えない','良',H1(idx('o')),half(''))
addn(1,'共有 選ぶ前に書く','悪',H1(idx('o')),half(W2('a',200)))
addn(1,'共有 選ぶ前に書く 後で確かめる','良',H1(SAFE('o')),half(W2('a',200)))
addn(1,'共有 条件つきで書く','悪',H1(idx('o')),half(sel(W2('a',200),'unit')+';'))
addn(1,'共有 範囲の中を書く','良',H1(SAFE('o')),half(W2('a',3)))
addn(1,'共有 補助関数で書く','悪',H1(idx('o')),half('poke2(a, d);',extra='fn poke2(a: ptr<Node>, d: ref<read,LifetimeDomain>) -> unit { '+W2('a',200)+'}\n'))
# 選ばれなかった方だけを変える（安全だが、断られてもよい対照）と、選ばれた方だけを変える
LOSE=lambda A,B: sel(W2(A,200),W2(B,200).replace('let w','let z').replace('store(w','store(z'))+';'
addn(1,'共有 選ばれた方だけを変える','悪',H1(idx('o')),half(LOSE('a','b')))
addn(1,'共有 選ばれなかった方だけを変える','良',H1(idx('o')),half(LOSE('b','a')))
# ---- 行3: ptr を受け取り、指す先だけを使う
SELF='let w = ref_from_ptr(write, p, d); store(w@seal, u8(250)); '
addn(3,'ptr 指す先だけ書く','良',ga(B3+idx('o')),PV%(SELF+'unit'))
addn(3,'ptr 指す先をたどって書く','悪',ga(B3+idx('o')),PV%(VIA.replace('root','p')+'unit'))
B3b='loan_read(dd) { |s| poke(gr, s) }; let o = loan_read(dd) { |s| let r = ref_from_ptr(read, ar, s); match read(r@next) { None => { u8(0) }, Some(z) => { let w = ref_from_ptr(read, z, s); read(w@seal) }, } }; '+fin('ar','ao','k')+fin('gr','go','g')+'finalize_domain(dd); '
addn(3,'ptr の先を、別の道（リンク）で読む','悪',ga(B3b+idx('o')),PV%(SELF+'unit'))
CUT='let w = ref_from_ptr(write, p, d); let n = replace(w@next, Option<ptr<Node>>::None); unit'
B3c='let q = ar; loan_read(dd) { |s| poke(ar, s) }; let o = loan_read(dd) { |s| let r = ref_from_ptr(read, q, s); match read(r@next) { None => { u8(250) }, Some(z) => { u8(1) }, } }; '+fin('ar','ao','k')+fin('gr','go','g')+'finalize_domain(dd); '
addn(3,'ptr のリンクを切る','悪',ga(B3c+idx('o')),PV%CUT); addn(3,'ptr のリンクを切らない','良',ga(B3c+idx('o')),PV%'unit')
addn(3,'2つの ptr が同じ物','悪',ga('let v = loan_read(dd) { |s| both(gr, gr, s) }; '+fin('ar','ao','k')+fin('gr','go','g')+'finalize_domain(dd); '+idx('v')),'fn both(p: ptr<Node>, q: ptr<Node>, d: ref<read,LifetimeDomain>) -> u8 { let a = ref_from_ptr(write, p, d); let b = ref_from_ptr(write, q, d); store(a@seal, u8(1)); store(b@seal, u8(250)); read(a@seal) }\n')
addn(3,'2つの ptr が別の物','良',ga('let v = loan_read(dd) { |s| both(ar, gr, s) }; '+fin('ar','ao','k')+fin('gr','go','g')+'finalize_domain(dd); '+idx('v')),'fn both(p: ptr<Node>, q: ptr<Node>, d: ref<read,LifetimeDomain>) -> u8 { let a = ref_from_ptr(write, p, d); let b = ref_from_ptr(write, q, d); store(a@seal, u8(1)); store(b@seal, u8(250)); read(a@seal) }\n')
# ---- 行4: link を持つ値を ref で借りる。たどらなくても、link を切る事はできる
RC='fn cut(w: ref<write,Node>) -> unit { %s }\n'
B4='loan_read(dd) { |s| let w = ref_from_ptr(write, ar, s); cut(w) }; let o = loan_read(dd) { |s| let r = ref_from_ptr(read, ar, s); match read(r@next) { None => { u8(250) }, Some(z) => { u8(1) }, } }; '+fin('ar','ao','k')+fin('gr','go','g')+'finalize_domain(dd); '
addn(4,'ref で借りて link を切る','悪',ga(B4+idx('o')),RC%'let n = replace(w@next, Option<ptr<Node>>::None); unit')
addn(4,'ref で借りて link は変えない','良',ga(B4+idx('o')),RC%'store(w@seal, u8(9))')
# ---- 行3: 指す先の終わり、行2: Domainの終わり
# ptr の指す先だけを終える関数は書けない（引数に ref<exclusive_read, …> を置けない、P2-EXPECTED-MODE）
ED='fn endit(d: LifetimeDomain) -> unit { finalize_domain(d) }\n'
addn(2,'Domain を終える 依存なし','良',ga((fin('ar','ao','k')+fin('gr','go','g')+'endit(dd); ')+'u8(1)'),ED); addn(2,'Domain を終える 生きた物が残る','悪',ga('endit(dd); u8(1)'),ED)
# ---- 行5: 引数が1つの場所に決まらない。「変わったかもしれない」だけでは、持ち主の入替えで借りた範囲が終わることが出ない
H2='match try_heap_array<u8>(usize(8)) { None => { u8(0) }, Some(x) => { match try_heap_array<u8>(usize(8)) { None => { release_heap(x); u8(0) }, Some(y) => { %s }, } }, }'
BAG='struct Bag { data: HeapArray<u8>, tag: u8 }\n'
CLS=lambda v: f'let Bag {{ data: {v}d, tag: {v}t }} = {v}; release_heap({v}d); '
SW=BAG+'fn swapin(w: ref<write,Bag>, n: HeapArray<u8>) -> HeapArray<u8> { replace(w@data, n) }\n'
def h5(mid,after): return H2%('match try_heap_array<u8>(usize(1)) { None => { release_heap(x); release_heap(y); u8(0) }, Some(n) => { let bx = Bag { data: x, tag: u8(0) }; let by = Bag { data: y, tag: u8(0) }; let o = loan_write(bx) { |wx| loan_write(by) { |wy| let w = if (c) { wx } else { wy }; '+mid+' } }; '+after+CLS('bx')+CLS('by')+'o }, }')
add(5,'候補2つ 入替え後に古い範囲を読む','悪','',h5('let s = array_span(wy@data); let old = swapin(w, n); release_heap(old); read(element(s, usize(0)))',''),SW)
add(5,'候補2つ 入替え後に古い長さを使う','悪','',h5('let old = swapin(w, n); release_heap(old); let s = array_span(wy@data); read(element(s, usize(5)))',''),SW)
add(5,'候補2つ 入替え後に確かめて読む','良','',h5('let old = swapin(w, n); release_heap(old); let s = array_span(wy@data); if (usize(5) < len(s)) { read(element(s, usize(5))) } else { u8(0) }',''),SW)
# ---- 行11: 等しさ。同じ場所なら「出口の *a は v」は偽
S2='fn put(a: ref<write,u8>, b: ref<write,u8>, v: u8, w: u8) -> unit { store(a, v); store(b, w) }\n'
add(11,'等しさ 別の場所','良','','let x = u8(0); let y = u8(0); loan_write(x) { |a| loan_write(y) { |b| put(a, b, u8(1), u8(250)) } }; let o = loan_read(x) { |r| read(r) }; '+idx('o'),S2)
add(11,'等しさ 同じ場所','悪','','let x = u8(0); loan_write(x) { |a| put(a, a, u8(1), u8(250)) }; let o = loan_read(x) { |r| read(r) }; '+idx('o'),S2)
add(11,'等しさ 前の値を返すが先に書いた','悪','','let x = u8(1); let o = loan_write(x) { |a| late(a, a) }; '+idx('o'),'fn late(a: ref<write,u8>, b: ref<write,u8>) -> u8 { store(b, u8(250)); read(a) }\n')
add(11,'等しさ 前の値 別の場所','良','','let x = u8(1); let y = u8(0); let o = loan_write(x) { |a| loan_write(y) { |b| late(a, b) } }; '+idx('o'),'fn late(a: ref<write,u8>, b: ref<write,u8>) -> u8 { store(b, u8(250)); read(a) }\n')
# ---- 行7: 循環する呼出し。書ける所は、受け取った持ち主の中も
add(7,'再帰 借りた struct の中身','悪',BAG,'match try_heap_array<u8>(usize(4)) { None => { u8(0) }, Some(x) => { let bx = Bag { data: x, tag: u8(1) }; loan_write(bx) { |w| rec(w, u8(3)) }; '+CLS('bx')+idx('bxt')+' }, }','fn rec(w: ref<write,Bag>, n: u8) -> unit { if (n == u8(0)) { store(w@tag, u8(200)) } else { rec(w, n - u8(1)) } }\n')
add(7,'再帰 場所への書込み','悪','','let x = u8(1); loan_write(x) { |w| rec(w, u8(3)) }; let o = loan_read(x) { |r| read(r) }; '+idx('o'),'fn rec(w: ref<write,u8>, n: u8) -> unit { if (n == u8(0)) { store(w, u8(200)) } else { rec(w, n - u8(1)) } }\n')
# ---- まだ分からない1: 効果が、呼ぶ側の使っている所に当たる。本体なら通る例
SUM='sum Sh { Two(u8), No }\n'
def pay(call,more,ok,name): add(0,name,ok,SUM,'let x = Sh::Two(u8(2)); let o = loan_write(x) { |w| match w { Two(r) => { '+call+' read(r) }, No => { u8(0) }, } }; '+idx('o'),more)
MAY='fn may(w: ref<write,Sh>, p: bool) -> unit { if (p) { store(w, Sh::No) } else { unit } }\n'
pay('may(w, false);',MAY,'良','使用中の所 条件が偽なら書かない'); pay('may(w, true);',MAY,'悪','使用中の所 書く'); pay('may(w, c);',MAY,'悪','使用中の所 実行時の条件')
NB='fn mayn(w: ref<write,Sh>, n: u8) -> unit { if (u8(10) < n) { store(w, Sh::No) } else { unit } }\n'
pay('mayn(w, u8(3));',NB,'良','使用中の所 数の条件で書かない')
EA='fn sete(w: ref<write,Array<u8,4>>, i: usize) -> unit { if (i < usize(4)) { store(element(array_span(w), i), u8(200)) } else { unit } }\n'
add(0,'使用中の所 別の要素','良','','let x = Array<u8,4> { u8(1), u8(2), u8(3), u8(0) }; let o = loan_write(x) { |w| let s = array_span(w); let r = element(s, usize(0)); sete(w, usize(2)); read(r) }; '+idx('o'),EA)
add(0,'使用中の所 同じ要素','悪','','let x = Array<u8,4> { u8(1), u8(2), u8(3), u8(0) }; let o = loan_write(x) { |w| let s = array_span(w); let r = element(s, usize(0)); sete(w, usize(0)); read(r) }; '+idx('o'),EA)
MH=BAG+'fn mayh(w: ref<write,Bag>, n: HeapArray<u8>, p: bool) -> HeapArray<u8> { if (p) { replace(w@data, n) } else { n } }\n'
def hh(p): return H2%('let bx = Bag { data: x, tag: u8(0) }; let o = loan_write(bx) { |w| let s = array_span(w@data); let old = mayh(w, y, '+p+'); release_heap(old); read(element(s, usize(0))) }; '+CLS('bx')+'o')
add(0,'使用中の所 入替えの条件が偽','良','',hh('false'),MH); add(0,'使用中の所 入替える','悪','',hh('true'),MH); add(0,'使用中の所 入替え 実行時','悪','',hh('c'),MH)
PAY='fn inner(w: ref<write,Sh>) -> unit { match w { Two(q) => { store(q, u8(%s)) }, No => { unit }, } }\n'
pay('inner(w);',PAY%'3','良','使用中の所 中身だけ書く'); pay('inner(w);',PAY%'200','悪','使用中の所 中身に範囲外を書く')
PAR='struct Par { a: u8, b: u8 }\n'
A4=ARR
def par(call,more,ok,name): add(0,name,ok,PAR,'let x = Par { a: u8(1), b: u8(1) }; let o = loan_write(x) { |w| let r = w@a; '+call+' read(r) }; '+idx('o'),more)
par('pb(w);','fn pb(w: ref<write,Par>) -> unit { store(w@b, u8(200)) }\n','良','使用中の所 別の欄だけ書く')
par('pall(w);','fn pall(w: ref<write,Par>) -> unit { let z = replace(w, Par { a: u8(200), b: u8(1) }); unit }\n','悪','使用中の所 全体を書く')
par('pback(w);','fn pback(w: ref<write,Par>) -> unit { let z = replace(w@b, u8(7)); store(w@b, z) }\n','良','使用中の所 別の欄を書いて戻す')
RD='fn same(w: ref<write,Sh>, n: u8) -> u8 { if (n < n) { store(w, Sh::No); n } else { n } }\n'
pay('let u = same(w, u8(3));',RD,'良','使用中の所 来ない枝だけで書く')
FX='fn fix(w: ref<write,Sh>) -> unit { match w { Two(q) => { unit }, No => { store(w, Sh::No) }, } }\n'
pay('fix(w);',FX,'良','使用中の所 来ない腕だけで書く'); pay('fix(w);',FX.replace('Two(q) => { unit }, No => { store(w, Sh::No) }','No => { unit }, Two(q) => { store(w, Sh::No) }'),'悪','使用中の所 来る腕で書く')
HOW='sum How { Skip, Put }\nfn how(w: ref<write,Sh>, h: How) -> unit { match h { Skip => { unit }, Put => { store(w, Sh::No) }, } }\n'
pay('how(w, How::Skip);',HOW,'良','使用中の所 選んだ腕では書かない'); pay('how(w, How::Put);',HOW,'悪','使用中の所 選んだ腕で書く')
pay('if (false) { store(w, Sh::No) } else { unit };','','良','使用中の所 関数なし 偽の条件')
pay('match How::Skip { Skip => { unit }, Put => { store(w, Sh::No) }, };','sum How { Skip, Put }\n','良','使用中の所 関数なし 選んだ腕では書かない')
MO=BAG+'fn mo(w: ref<write,Bag>, n: Option<HeapArray<u8>>) -> unit { match n { None => { unit }, Some(m) => { let old = replace(w@data, m); release_heap(old) }, } }\n'
def ho(a,rest): return H2%('let bx = Bag { data: x, tag: u8(0) }; let o = loan_write(bx) { |w| let s = array_span(w@data); mo(w, '+a+'); read(element(s, usize(0))) }; '+rest+CLS('bx')+'o')
add(0,'使用中の所 渡す物が無い','良','',ho('Option<HeapArray<u8>>::None','release_heap(y); '),MO); add(0,'使用中の所 渡す物が有る','悪','',ho('Option<HeapArray<u8>>::Some(y)',''),MO)
# 使っている長さ: 呼んだ後も同じ span を使う
BE='fn fill(w: ref<write,Bag>) -> unit { let s = array_span(w@data); if (usize(5) < len(s)) { store(element(s, usize(5)), u8(%s)) } else { unit } }\n'
def be(v,ok,n): add(0,n,ok,BAG,H2%('release_heap(y); let bx = Bag { data: x, tag: u8(0) }; let o = loan_write(bx) { |w| let s = array_span(w@data); store(element(s, usize(5)), u8(1)); fill(w); read(element(s, usize(5))) }; '+CLS('bx')+(SAFE('o') if ok=='良' else idx('o'))),BE%v)
be('2','良','使用中の範囲 要素だけ書く'); be('200','悪','使用中の範囲 要素に範囲外を書く')
# 候補が決まらない: 実行時の番号、2つの ref の選択
EW='fn sets(w: ref<write,u8>, v: u8) -> unit { store(w, v) }\n'
def ri(v,ok,n): add(5,n,ok,'','let x = Array<u8,4> { u8(1), u8(2), u8(3), u8(0) }; let i = if (c) { usize(0) } else { usize(2) }; let o = loan_write(x) { |w| let s = array_span(w); sets(element(s, i), u8(%s)); read(element(s, usize(0))) }; '%v+(SAFE('o') if ok=='良' else idx('o')),EW)
ri(2,'良','実行時の番号の要素に範囲内を書く'); ri(200,'悪','実行時の番号の要素に範囲外を書く')
def rj(v,ok,n): add(5,n,ok,'','let x = u8(1); let y = u8(2); let o = loan_write(x) { |wx| loan_write(y) { |wy| let w = if (c) { wx } else { wy }; sets(w, u8(%s)) } }; let o2 = loan_read(x) { |r| read(r) }; '%v+idx('o2'),EW)
rj(3,'良','2つの ref の選択 範囲内を書く'); rj(200,'悪','2つの ref の選択 範囲外を書く')
# 条件と結果の対応: 長さ8と4から選ぶ（今のmainは通る。失わない事を見る）
LEN='match try_heap_array<u8>(usize(8)) { None => { u8(0) }, Some(a) => { match try_heap_array<u8>(usize(4)) { None => { release_heap(a); u8(0) }, Some(b) => { let k = pick(a, b, %s); let o = if (c) { loan_read(k) { |h| let s = array_span(h); read(element(s, usize(%s))) } } else { u8(0) }; release_heap(k); o }, } }, }'
PK='fn pick(a: HeapArray<u8>, b: HeapArray<u8>, p: bool) -> HeapArray<u8> { if (p) { release_heap(b); a } else { release_heap(a); b } }\n'
for p,i,ok in (('c',7,'良'),('c',8,'悪'),('!c',7,'悪'),('d',7,'悪'),('d',3,'良')): add(0,f'長さ8と4 条件{p} 番号{i}',ok,'',LEN%(p,i),PK)
if __name__=='__main__':
    if ARM: L=[g for g in L if g[0]==1]
    for k in sys.argv[1:]:
        with ThreadPoolExecutor(4) as p: R=list(p.map(lambda g: run.run(k,g[3]),L))
        c=collections.Counter(); print('##',k)
        for (w,n,ok,t),(q,l,g,r) in zip(L,R):
            c[ok+('受理' if q==0 else '断る')]+=1; f='  '
            if ok=='悪' and (q==0 or l==0): f='!!! 誤受理'
            elif r and r!='動いた': f='!!! '+r
            elif (q==0)!=(l==0): f='食い違い'
            print(f,w,ok,n,q,l,g)
        print(dict(c))
