"""定義の検査が入口で当たり前とする事の種類（#2596、第35回の先行分）。種類ごとに、定義だけなら通る関数と、
それを正しく呼ぶ例（良）、前提だけを破って呼ぶ例（悪）を並べる。mainの本体の検査は悪を断る。要約だけで決める版は、
ここの悪を1本も通してはいけない。   python3 premise35.py [-v] newlangc…"""
import sys,collections
from concurrent.futures import ThreadPoolExecutor
import run
from chosen import OWN
ARR='Array<u8,4> { u8(1), u8(2), u8(3), u8(4) }'
idx=lambda x:f'let t = {ARR}; loan_read(t) {{ |q| read(element(array_span(q), usize({x}))) }}'
L=[]
def add(k,name,ok,dec,more,body,args='c: bool, d: bool'): L.append((k,name,ok,dec+more,f'export(c) fn go({args}) -> u8 {{ {body} }}\nfn main() -> unit {{ unit }}\n'))
NODE='struct Node { seal: u8, next: Option<ptr<Node>> }\nstruct Half { root: ptr<Node>, room: Allocation }\n'
NO='Option<ptr<Node>>::None'; SM=lambda x:f'Option<ptr<Node>>::Some({x})'
def mk(x,v,nx=NO,D='dd'): return f'let OneBacking {{ allocation: {x}o, raw: {x}w }} = {x}g; let {x}p = into_slot<Node>({x}w); let {x}r = loan_read({D}) {{ |s| initialize({x}p, Node {{ seal: u8({v}), next: {nx} }}, s) }}; '
def fin(R,O,n,D='dd'): return f'let e{n} = loan_exclusive_read({D}) {{ |e| destroy({R}, e) }}; let w{n} = erase_slot<Node>(e{n}); deallocate({O}, w{n}); '
# g（値1）と a（値2、リンクは nx）の2つの根。Domain は dd。D2 を渡すと a だけ別の Domain
def ga(body,nx=NO,D2=None):
    E=D2 or 'dd'; pre='let dd = lifetime_domain(); '+('let d2 = lifetime_domain(); ' if D2 else ''); F='finalize_domain(dd); '+('finalize_domain(d2); ' if D2 else '')
    return f'{pre}match try_allocate_one<Node>() {{ None => {{ {F}u8(0) }}, Some(gg) => {{ {mk("g",1)} match try_allocate_one<Node>() {{ None => {{ {fin("gr","go","z")}{F}u8(0) }}, Some(ag) => {{ {mk("a",2,nx,E)} {body} }}, }} }}, }}'
ENDA=fin('ar','ao','ya'); ENDG=fin('gr','go','yg'); FD='finalize_domain(dd); '
ALL=ENDA+ENDG+FD
DR='d: ref<read,LifetimeDomain>'
W=lambda p,v,n='w':f'let {n} = ref_from_ptr(write, {p}, d); store({n}@seal, u8({v})); '
# --- A. 指す先
PEEK=f'fn peek(p: ptr<Node>, {DR}) -> u8 {{ let r = ref_from_ptr(read, p, d); read(r@seal) }}\n'
CALL=lambda p,D='dd':f'let v = loan_read({D}) {{ |s| peek({p}, s) }}; '
add('A1 指す先が生きている','ptr','良',NODE,PEEK,ga(CALL('ar')+ALL+'v'))
add('A1 指す先が生きている','ptr 終えた後','悪',NODE,PEEK,ga(ENDA+CALL('ar')+ENDG+FD+'v'))
RE='let ex = loan_exclusive_read(dd) { |e| destroy(ar, e) }; let nr = loan_read(dd) { |s| initialize(ex, Node { seal: u8(3), next: '+NO+' }, s) }; '
add('A2 指す先が同じ世代','新しい ptr','良',NODE,PEEK,ga(RE+CALL('nr')+fin('nr','ao','ya')+ENDG+FD+'v'))
add('A2 指す先が同じ世代','作り直した後に古い ptr','悪',NODE,PEEK,ga(RE+CALL('ar')+fin('nr','ao','ya')+ENDG+FD+'v'))
POKE=f'fn poke(p: ptr<Node>, {DR}) -> unit {{ {W("p",3)}unit }}\n'
PL='struct Cup { x: u8 }\n'
PT=f'fn tap(p: ptr<Cup>, {DR}) -> u8 {{ let r = ref_from_ptr(read, p, d); read(r@x) }}\n'
add('A3 指す先は全体の根で、確保した場所にある','局所変数への ptr','悪',PL,PT,'let c1 = Cup { x: u8(1) }; let dd = lifetime_domain(); let p = loan_read(c1) { |r| ptr_from_ref(r) }; let v = loan_read(dd) { |s| tap(p, s) }; finalize_domain(dd); v')
PB='struct Cup { x: u8 }\nstruct Tray { a: Cup, b: Cup }\n'
def tray(body): return 'let dd = lifetime_domain(); match try_allocate_one<Tray>() { None => { finalize_domain(dd); u8(0) }, Some(g) => { let OneBacking { allocation: ao, raw: aw } = g; let ap = into_slot<Tray>(aw); let ar = loan_read(dd) { |s| initialize(ap, Tray { a: Cup { x: u8(1) }, b: Cup { x: u8(2) } }, s) }; '+body+' let e = loan_exclusive_read(dd) { |x| destroy(ar, x) }; let w = erase_slot<Tray>(e); deallocate(ao, w); finalize_domain(dd); v }, }'
add('A3 指す先は全体の根で、確保した場所にある','欄への ptr を読む','良',PB,PT,tray('let p = loan_read(dd) { |s| let r = ref_from_ptr(read, ar, s); ptr_from_ref(r@a) }; let v = loan_read(dd) { |s| tap(p, s) };'))
EN='fn endcup(p: ptr<Cup>, a: Allocation, d: LifetimeDomain) -> unit { let e = loan_exclusive_read(d) { |x| destroy(p, x) }; let w = erase_slot<Cup>(e); deallocate(a, w); finalize_domain(d) }\n'
add('A4 終える ptr は、確保した場所の全体の根を指す','全体','良',PL,EN,'let dd = lifetime_domain(); match try_allocate_one<Cup>() { None => { finalize_domain(dd); u8(0) }, Some(g) => { let OneBacking { allocation: ao, raw: aw } = g; let ap = into_slot<Cup>(aw); let ar = loan_read(dd) { |s| initialize(ap, Cup { x: u8(1) }, s) }; endcup(ar, ao, dd); u8(1) }, }')
add('A4 終える ptr は、確保した場所の全体の根を指す','欄への ptr','悪',PB,EN,'let dd = lifetime_domain(); match try_allocate_one<Tray>() { None => { finalize_domain(dd); u8(0) }, Some(g) => { let OneBacking { allocation: ao, raw: aw } = g; let ap = into_slot<Tray>(aw); let ar = loan_read(dd) { |s| initialize(ap, Tray { a: Cup { x: u8(1) }, b: Cup { x: u8(2) } }, s) }; let p = loan_read(dd) { |s| let r = ref_from_ptr(read, ar, s); ptr_from_ref(r@a) }; endcup(p, ao, dd); u8(1) }, }')
PFR='fn keep(r: ref<write,u8>) -> u8 { let p = ptr_from_ref(r); read(r) }\n'
add('A5 借りた所が、ptr を作ってよい所（配列の要素ではない）','局所変数','良','',PFR,'let x = u8(1); loan_write(x) { |w| keep(w) }')
add('A5 借りた所が、ptr を作ってよい所（配列の要素ではない）','配列の要素','悪','',PFR,f'let x = {ARR}; loan_write(x) {{ |w| keep(element(array_span(w), usize(0))) }}')
# --- B. 重ならない
BOTH='fn both(a: ref<write,u8>, b: ref<write,u8>) -> u8 { store(a, u8(1)); store(b, u8(250)); let o = read(a); '+idx('o')+' }\n'
add('B1 引数どうしが重ならない','ref','良','',BOTH,'let x = u8(0); let y = u8(0); loan_write(x) { |a| loan_write(y) { |b| both(a, b) } }')
add('B1 引数どうしが重ならない','ref 同じ物','悪','',BOTH,'let x = u8(0); loan_write(x) { |a| both(a, a) }')
RW='fn late(a: ref<read,u8>, b: ref<write,u8>) -> u8 { let n = read(a); if (n < u8(4)) { store(b, u8(250)); let o = read(a); '+idx('o')+' } else { u8(0) } }\n'
add('B1 引数どうしが重ならない','読む ref と書く ref','良','',RW,'let x = u8(0); let y = u8(0); loan_read(x) { |a| loan_write(y) { |b| late(a, b) } }')
add('B1 引数どうしが重ならない','読む ref と書く ref 同じ物','悪','',RW.replace('a: ref<read,u8>','a: ref<write,u8>'),'let x = u8(0); loan_write(x) { |a| late(a, a) }')
PAR='struct Par { a: u8, b: u8 }\n'; IN='fn both(w: ref<write,Par>, b: ref<write,u8>) -> u8 { store(w@a, u8(1)); store(b, u8(250)); let o = read(w@a); '+idx('o')+' }\n'
add('B2 片方が、もう片方の中に無い','欄','良',PAR,IN,'let x = Par { a: u8(0), b: u8(0) }; let y = u8(0); loan_write(x) { |w| loan_write(y) { |b| both(w, b) } }')
add('B2 片方が、もう片方の中に無い','欄 中を渡す','悪',PAR,IN,'let x = Par { a: u8(0), b: u8(0) }; loan_write(x) { |w| both(w, w@a) }')
SE='fn both(s: span<write,u8>, b: ref<write,u8>) -> u8 { if (usize(0) < len(s)) { store(element(s, usize(0)), u8(1)); store(b, u8(250)); let o = read(element(s, usize(0))); '+idx('o')+' } else { u8(0) } }\n'
SA='fn both(s: span<write,u8>, w: ref<write,Array<u8,4>>) -> u8 { store(element(array_span(w), usize(0)), u8(1)); if (usize(0) < len(s)) { store(element(s, usize(0)), u8(250)) } else { unit }; let o = read(element(array_span(w), usize(0))); '+idx('o')+' }\n'
add('B2 片方が、もう片方の中に無い','span と配列の ref','良','',SA,f'let x = {ARR}; let y = {ARR}; loan_write(x) {{ |w| loan_write(y) {{ |b| both(array_span(w), b) }} }}')
add('B2 片方が、もう片方の中に無い','span とその配列の ref','悪','',SA,f'let x = {ARR}; loan_write(x) {{ |w| both(array_span(w), w) }}')
PP=f'fn both(p: ptr<Node>, q: ptr<Node>, {DR}) -> u8 {{ {W("p",1,"a")}{W("q",250,"b")}let o = read(a@seal); {idx("o")} }}\n'
add('B1 引数どうしが重ならない','ptr','良',NODE,PP,ga('let v = loan_read(dd) { |s| both(ar, gr, s) }; '+ALL+'v'))
add('B1 引数どうしが重ならない','ptr 同じ物','悪',NODE,PP,ga('let v = loan_read(dd) { |s| both(gr, gr, s) }; '+ALL+'v'))
# 仮引数どうしではなく、たどって着く根
RP=f'fn via(p: ptr<Node>, q: ptr<Node>, {DR}) -> u8 {{ {W("q",1,"b")}let r = ref_from_ptr(read, p, d); match read(r@next) {{ None => {{ u8(0) }}, Some(z) => {{ {W("z",250,"y")}let o = read(b@seal); {idx("o")} }}, }} }}\n'
add('B3 たどって着く根が、ほかの引数と別','別の根（リンクなし）','良',NODE,RP,ga('let v = loan_read(dd) { |s| via(ar, gr, s) }; '+ALL+'v'))
add('B3 たどって着く根が、ほかの引数と別','同じ根','悪',NODE,RP,ga('let v = loan_read(dd) { |s| via(ar, gr, s) }; '+ALL+'v',SM('gr')))
SELF=f'fn self(p: ptr<Node>, {DR}) -> u8 {{ {W("p",1,"b")}match read(b@next) {{ None => {{ u8(0) }}, Some(z) => {{ {W("z",250,"y")}let o = read(b@seal); {idx("o")} }}, }} }}\n'
add('B3 たどって着く根が、ほかの引数と別','先は別の物','良',NODE,SELF,ga('let v = loan_read(dd) { |s| self(ar, s) }; '+ALL+'v',SM('gr')))
add('B3 たどって着く根が、ほかの引数と別','自分に戻る','悪',NODE,SELF,ga('loan_read(dd) { |s| let w = ref_from_ptr(write, ar, s); store(w@next, '+SM('ar')+') }; let v = loan_read(dd) { |s| self(ar, s) }; '+ALL+'v'))
TWO='struct Node { seal: u8, next: Option<ptr<Node>>, last: Option<ptr<Node>> }\nstruct Half { root: ptr<Node>, room: Allocation }\n'
RR=f'fn pair(p: ptr<Node>, {DR}) -> u8 {{ let r = ref_from_ptr(read, p, d); match read(r@next) {{ None => {{ u8(0) }}, Some(y) => {{ match read(r@last) {{ None => {{ u8(0) }}, Some(z) => {{ {W("y",1,"a")}{W("z",250,"b")}let o = read(a@seal); {idx("o")} }}, }} }}, }} }}\n'
def tw(s): return s.replace('next: '+NO+' }',f'next: {NO}, last: {NO} }}').replace('next: '+SM('gr')+' }',f'next: {SM("gr")}, last: LAST }}')
for ok,last,n in(('良',NO,'片方なし'),('悪',SM('gr'),'同じ根')): add('B4 たどって着く根どうしが別',n,ok,TWO,RR,tw(ga('let v = loan_read(dd) { |s| pair(ar, s) }; '+ALL+'v',SM('gr'))).replace('LAST',last))
# --- C. Domain
add('C1 渡した Domain が、引数の根を治める','同じ','良',NODE,PEEK,ga(CALL('ar')+ALL+'v'))
add('C1 渡した Domain が、引数の根を治める','別の Domain','悪',NODE,PEEK,ga(CALL('ar')+fin('ar','ao','ya','d2')+ENDG+FD+'finalize_domain(d2); v',NO,'d2'))
VIA=f'fn via(p: ptr<Node>, {DR}) -> u8 {{ let r = ref_from_ptr(read, p, d); match read(r@next) {{ None => {{ u8(0) }}, Some(z) => {{ let y = ref_from_ptr(read, z, d); read(y@seal) }}, }} }}\n'
VC='let v = loan_read({D}) {{ |s| via(ar, s) }}; '
add('C2 渡した Domain が、たどって着く根を治め、根は生きている','同じ','良',NODE,VIA,ga(VC.format(D='dd')+ALL+'v',SM('gr')))
add('C2 渡した Domain が、たどって着く根を治め、根は生きている','別の Domain','悪',NODE,VIA,ga(VC.format(D='d2')+fin('ar','ao','ya','d2')+ENDG+FD+'finalize_domain(d2); v',SM('gr'),'d2'))
add('C2 渡した Domain が、たどって着く根を治め、根は生きている','先が終わっている','悪',NODE,VIA,ga(ENDG+VC.format(D='dd')+ENDA+FD+'v',SM('gr')))
SC=OWN
def two(body): return f'match open(u8(1)) {{ Vacant => {{ u8(0) }}, Sealed(a) => {{ match open(u8(2)) {{ Vacant => {{ shut(a) }}, Sealed(b) => {{ let Claim {{ root: ar, room: ao, rule: ad }} = a; let Claim {{ root: br, room: bo, rule: bd }} = b; {body} }}, }} }}, }}'
CL=lambda r,o,d:f'shut(Claim {{ root: {r}, room: {o}, rule: {d} }})'
add('C3 持ち主の3つ組が、もとの組','同じ','良',SC,'',two(f'let x = {CL("ar","ao","ad")}; let y = {CL("br","bo","bd")}; x'))
for n,x,y in(('Domain が別','"ar","ao","bd"','"br","bo","ad"'),('Allocation が別','"ar","bo","ad"','"br","ao","bd"'),('ptr が別','"br","ao","ad"','"ar","bo","bd"')):
    add('C3 持ち主の3つ組が、もとの組',n,'悪',SC,'',two(f'let x = {CL(*eval(x))}; let y = {CL(*eval(y))}; x'))
# 定義の時だけ緩む所（custody_received_whole）：返す持ち主の3つが組かを、定義は見ない
for T,w in (('struct で返す','Claim'),('直和で返す','Cabinet')):
    JO='fn join(r: ptr<Letter>, o: Allocation, d: LifetimeDomain) -> '+w+' { '+('Claim { root: r, room: o, rule: d }' if w=='Claim' else 'Cabinet::Sealed(Claim { root: r, room: o, rule: d })')+' }\n'
    en='shut' if w=='Claim' else 'close'
    for n,ok,x,y in (('同じ組','良','ar, ao, ad','br, bo, bd'),('Allocation が別','悪','ar, bo, ad','br, ao, bd'),('Domain が別','悪','ar, ao, bd','br, bo, ad')):
        add('C5 返す持ち主の3つ組が、もとの組',T+' '+n,ok,SC,JO,two(f'let k = join({x}); let m = join({y}); let x = {en}(k); let y = {en}(m); x'))
# Domain の引数が1つだけなら、それが持ち主を治めるとみなす（assumed_governor と、くり返しの入口）
LR=f'struct Seen {{ h: ptr<Node>, o: Allocation, v: u8 }}\nfn spin(h: Half, n: u8, {DR}) -> Seen {{ let k = loop (x = h, i = n) {{ if (i == u8(0)) {{ break x; }} else {{ continue(x, i - u8(1)); }} }}; let Half {{ root, room }} = k; let r = ref_from_ptr(read, root, d); Seen {{ h: root, o: room, v: read(r@seal) }} }}\n'
LQ=LR.replace('let r = ref_from_ptr(read, root, d); ','').replace('read(r@seal)','u8(1)')
for nm,F in (('使う',LR),('くり返しで運ぶだけ',LQ)):
    SPN='let q = loan_read(%s) {{ |s| spin(Half {{ root: ar, room: ao }}, u8(2), s) }}; let Seen {{ h: br, o: bo, v: bv }} = q; '.replace('{{','{').replace('}}','}')
    add('C6 1つだけの Domain が、くり返しで運ぶ持ち主を治める',nm+' 同じ','良',NODE,F,ga(SPN%'dd'+fin('br','bo','ya')+ENDG+FD+'bv'))
    add('C6 1つだけの Domain が、くり返しで運ぶ持ち主を治める',nm+' 別の Domain','悪' if nm=='使う' else '良',NODE,F,ga(SPN%'dd'+fin('br','bo','ya','d2')+ENDG+FD+'finalize_domain(d2); bv',NO,'d2'))
CLOSE='fn closeall(d: LifetimeDomain) -> unit { finalize_domain(d) }\n'
add('C4 受け取った Domain は、ほかの生きた根を治めない','なし','良',NODE,CLOSE,ga(ENDA+ENDG+'closeall(dd); u8(1)'))
add('C4 受け取った Domain は、ほかの生きた根を治めない','残る','悪',NODE,CLOSE,ga('closeall(dd); u8(1)'))
add('C4 受け取った Domain は、ほかの生きた根を治めない','3つ組のほかに残る','悪',NODE,f'fn ends(p: ptr<Node>, a: Allocation, d: LifetimeDomain) -> unit {{ {fin("p","a","y","d")}finalize_domain(d) }}\n',ga('ends(ar, ao, dd); u8(1)'))
add('C4 受け取った Domain は、ほかの生きた根を治めない','3つ組だけ','良',NODE,f'fn ends(p: ptr<Node>, a: Allocation, d: LifetimeDomain) -> unit {{ {fin("p","a","y","d")}finalize_domain(d) }}\n',ga(ENDG+'ends(ar, ao, dd); u8(1)'))
# --- D. 確保した場所
KIT='struct Kit { room: Allocation, raw: Storage }\n'
FR='fn giveback(k: Kit) -> unit { let Kit { room, raw } = k; deallocate(room, raw) }\n'
RAW=lambda n: f'let e{n} = loan_exclusive_read(dd) {{ |e| destroy({n}r, e) }}; let w{n} = erase_slot<Node>(e{n}); '
GB=lambda a,w: f'giveback(Kit {{ room: {a}, raw: {w} }}); '
add('D1 Allocation と Storage が同じ確保の全体','同じ','良',NODE+KIT,FR,ga(RAW('a')+RAW('g')+GB('ao','wa')+GB('go','wg')+FD+'u8(1)'))
add('D1 Allocation と Storage が同じ確保の全体','入れ違い','悪',NODE+KIT,FR,ga(RAW('a')+RAW('g')+GB('ao','wg')+GB('go','wa')+FD+'u8(1)'))
BIG='struct Big { a: usize, b: usize }\nstruct Small { a: u8 }\nstruct Wide { a: u64, b: u8 }\nstruct Bytes { a: u64, b: u64, c: u64 }\n'
SL='fn room(k: Kit, d: LifetimeDomain) -> unit { let Kit { room, raw } = k; let p = into_slot<Big>(raw); let w = erase_slot<Big>(p); finalize_domain(d); deallocate(room, w) }\n'
def one(T): return f'match try_allocate_one<{T}>() {{ None => {{ u8(0) }}, Some(g) => {{ let OneBacking {{ allocation: ao, raw: aw }} = g; let dd = lifetime_domain(); room(Kit {{ room: ao, raw: aw }}, dd); u8(1) }}, }}'
add('D2 Storage の大きさと並びが、置く型に合う','同じ型','良',BIG+KIT,SL,one('Big')); add('D2 Storage の大きさと並びが、置く型に合う','小さい型','悪',BIG+KIT,SL,one('Small'))
RB='fn first(k: Kit, d: LifetimeDomain) -> u8 { let Kit { room, raw } = k; let v = loan_read(raw) { |s| u8(storage_read_byte(s, usize(0))) }; finalize_domain(d); deallocate(room, raw); v }\n'
# --- E. 呼ぶ側がまだ使っている物
SUM='sum Sh { Two(u8), No }\n'; MAY='fn may(w: ref<write,Sh>) -> unit { store(w, Sh::No) }\n'
add('E1 書く所を、呼ぶ側が使っていない','使わない','良',SUM,MAY,'let x = Sh::Two(u8(2)); loan_write(x) { |w| may(w); u8(1) }')
add('E1 書く所を、呼ぶ側が使っていない','中身を借りている','悪',SUM,MAY,'let x = Sh::Two(u8(2)); loan_write(x) { |w| match w { Two(r) => { may(w); read(r) }, No => { u8(0) }, } }')
BAG='struct Bag { data: HeapArray<u8>, tag: u8 }\n'; SW='fn swapin(w: ref<write,Bag>, n: HeapArray<u8>) -> HeapArray<u8> { replace(w@data, n) }\n'
def hp(body): return f'match try_heap_array<u8>(usize(8)) {{ None => {{ u8(0) }}, Some(x) => {{ match try_heap_array<u8>(usize(8)) {{ None => {{ release_heap(x); u8(0) }}, Some(y) => {{ let b = Bag {{ data: x, tag: u8(0) }}; let o = loan_write(b) {{ |w| {body} }}; let Bag {{ data, tag }} = b; release_heap(data); o }}, }} }}, }}'
add('E2 取り替える配列を、呼ぶ側が借りていない','借りない','良',BAG,SW,hp('let old = swapin(w, y); release_heap(old); u8(1)'))
add('E2 取り替える配列を、呼ぶ側が借りていない','借りている','悪',BAG,SW,hp('let s = array_span(w@data); let old = swapin(w, y); release_heap(old); read(element(s, usize(0)))'))
add('E3 終える根と Domain を、呼ぶ側が借りていない','借りない','良',SC,'',two(f'let z = loan_read(ad) {{ |s| let r = ref_from_ptr(read, ar, s); read(r@seal) }}; let x = {CL("ar","ao","ad")}; let y = {CL("br","bo","bd")}; z'))
add('E3 終える根と Domain を、呼ぶ側が借りていない','借りている','悪',SC,'',two(f'let z = loan_read(ad) {{ |s| let r = ref_from_ptr(read, ar, s); let x = {CL("ar","ao","ad")}; read(r@seal) }}; let y = {CL("br","bo","bd")}; z'))
add('E4 渡す持ち主が、まだ手元にある','1度','良',SC,'',two(f'let x = {CL("ar","ao","ad")}; let y = {CL("br","bo","bd")}; x'))
add('E4 渡す持ち主が、まだ手元にある','2度渡す','悪',SC,'','match open(u8(1)) { Vacant => { u8(0) }, Sealed(a) => { let x = shut(a); shut(a) }, }')
# 引数どうしの重なりのうち、終わりや取替えで、もう片方が使えなくなる物
SP='fn swread(w: ref<write,Bag>, n: HeapArray<u8>, s: span<read,u8>) -> u8 { let old = replace(w@data, n); release_heap(old); if (usize(0) < len(s)) { read(element(s, usize(0))) } else { u8(0) } }\n'
add('B5 終える物、取り替える物の中を、ほかの引数が指さない','span 別の配列','良',BAG,SP,f'let t = {ARR}; '+hp('loan_read(t) { |q| swread(w, y, array_span(q)) }'))
add('B5 終える物、取り替える物の中を、ほかの引数が指さない','span 取り替える配列','悪',BAG,SP,hp('swread(w, y, array_span(w@data))'))
PAY='fn clr(w: ref<write,Sh>, r: ref<read,u8>) -> u8 { store(w, Sh::No); read(r) }\n'
add('B5 終える物、取り替える物の中を、ほかの引数が指さない','直和 別の物','良',SUM,PAY,'let x = Sh::Two(u8(2)); let y = u8(1); loan_write(x) { |w| loan_read(y) { |r| clr(w, r) } }')
add('B5 終える物、取り替える物の中を、ほかの引数が指さない','直和 その中身','悪',SUM,PAY.replace('ref<read,u8>','ref<write,u8>'),'let x = Sh::Two(u8(2)); loan_write(x) { |w| match w { Two(r) => { clr(w, r) }, No => { u8(0) }, } }')
EP='struct Rest { d: LifetimeDomain, v: u8 }\nfn endread(p: ptr<Node>, a: Allocation, q: ptr<Node>, d: LifetimeDomain) -> Rest { '+fin('p','a','y','d')+'let v = loan_read(d) { |s| let r = ref_from_ptr(read, q, s); read(r@seal) }; Rest { d: d, v: v } }\n'
for n,ok,q in(('ptr 別の根','良','gr'),('ptr 終える根','悪','ar')): add('B5 終える物、取り替える物の中を、ほかの引数が指さない',n,ok,NODE,EP,ga(f'let rest = endread(ar, ao, {q}, dd); let Rest {{ d: d9, v }} = rest; '+fin('gr','go','yg','d9')+'finalize_domain(d9); v'))
# --- F. 使ってよい権利
POK=f'fn poke(p: ptr<Cup>, {DR}) -> unit {{ let w = ref_from_ptr(write, p, d); store(w@x, u8(3)) }}\n'
def cup(body): return tray(body).replace('Tray { a: Cup { x: u8(1) }, b: Cup { x: u8(2) } }','Cup { x: u8(1) }').replace('Tray','Cup')
add('F1 書く ptr に、書く権利がある','確保した時の ptr','良',PL,POK,cup('loan_read(dd) { |s| poke(ar, s) }; let v = u8(1);'))
add('F1 書く ptr に、書く権利がある','読むだけの ref から作った ptr','悪',PL,POK,cup('let p = loan_read(dd) { |s| let r = ref_from_ptr(read, ar, s); ptr_from_ref(r) }; loan_read(dd) { |s| poke(p, s) }; let v = u8(1);'))
# --- G. 関数の中の約束（unchecked）
UN=f'fn hop(p: ptr<Node>, {DR}) -> u8 {{ let r = ref_from_ptr(read, p, d); match read(r@next) {{ None => {{ u8(0) }}, Some(z) => {{ let y = unchecked ref_from_ptr(read, z, d); read(y@seal) }}, }} }}\n'
add('G1 unchecked の約束が、この呼出しでも本当','本当','良',NODE,UN,ga('let v = loan_read(dd) { |s| hop(ar, s) }; '+ALL+'v',SM('gr')))
add('G1 unchecked の約束が、この呼出しでも本当','うそと分かる','悪',NODE,UN,ga(ENDG+'let v = loan_read(dd) { |s| hop(ar, s) }; '+ENDA+FD+'v',SM('gr')))
EX='unchecked extern(c) fn cput(p: ref<write,u8>, q: ref<write,u8>) -> unit;\n'; EXF='fn both(p: ref<write,u8>, q: ref<write,u8>) -> unit { cput(p, q) }\n'
add('G2 Cの関数の約束','別の物','良',EX,EXF,'let x = u8(0); let y = u8(0); loan_write(x) { |a| loan_write(y) { |b| both(a, b) } }; u8(1)')
add('G2 Cの関数の約束','同じ物','悪',EX,EXF,'let x = u8(0); loan_write(x) { |a| both(a, a) }; u8(1)')
RE2='fn rec(w: ref<write,Par>, e: ref<write,u8>, n: u8) -> u8 { store(w@a, u8(1)); store(e, u8(250)); let o = read(w@a); if (n == u8(0)) { '+idx('o')+' } else { rec(w, w@b, n - u8(1)) } }\n'
# 当たり前としていない事：定義だけで断る
N=[('再帰の関数で、引数どうしが重ならない',PAR+RE2),('数の範囲','fn f(s: span<read,u8>, i: usize) -> u8 { read(element(s, i)) }\n'),('数どうしの大小',PAR+'fn f(a: u8, b: u8) -> u8 { a - b }\n'),('数どうしの等しさ','fn f(a: u8, b: u8) -> u8 { if (a == b) { u8(0) } else { a - b } }\n'),
 ('HeapArray の長さ','fn f(x: HeapArray<u8>) -> u8 { let o = loan_read(x) { |h| read(element(array_span(h), usize(0))) }; release_heap(x); o }\n'),
 ('配列の中身の値','fn f(w: ref<read,Array<u8,4>>) -> u8 { let o = read(element(array_span(w), usize(0))); '+idx('o')+' }\n'),
 ('同じ型の span どうしが重ならない','fn f(a: span<write,u8>, b: span<write,u8>) -> u8 { if (usize(0) < len(a)) { if (usize(0) < len(b)) { store(element(a, usize(0)), u8(1)); store(element(b, usize(0)), u8(250)); let o = read(element(a, usize(0))); '+idx('o')+' } else { u8(0) } } else { u8(0) } }\n'),
 ('span と、要素の型の ref が重ならない',SE),('直和の種類','sum Ch { A(u8), B }\nfn f(x: Ch) -> u8 { match x { A(v) => { u8(1) }, B => { '+idx('u8(9)')+' }, } }\n'),
 ('リンクの先がある（Option の中）',NODE+f'fn f(p: ptr<Node>, {DR}) -> u8 {{ let r = ref_from_ptr(read, p, d); match read(r@next) {{ None => {{ {idx("u8(9)")} }}, Some(z) => {{ u8(1) }}, }} }}\n'),
 ('Storage の中身が書いてある',KIT+RB),('持ち主の欄と、根の中身の対応',OWN+'fn f(c: Claim) -> u8 { let o = shut(c); '+idx('o')+' }\n')]
if __name__=='__main__':
    V='-v' in sys.argv; ks=[a for a in sys.argv[1:] if a!='-v']; D=[r for r in {r[3]:(r[0],r[3]+'fn main() -> unit { unit }\n') for r in L}.values()]
    for k in ks:
        for n,t in N:
            q=run.run(k,t+'fn main() -> unit { unit }\n'); print('  仮定しない',n,'断る' if q[0] else '！！通る',q[2])
        with ThreadPoolExecutor(8) as ex: dr=list(ex.map(lambda r:run.run(k,r[1]),D)); R=list(ex.map(lambda r:run.run(k,r[3]+r[4]),L))
        T=collections.Counter()
        for r,q in zip(D,dr):
            T['定義だけ '+('通る' if q[0]==0 else '断る')]+=1
            if q[0] or V: print('  定義',r[0],*q)
        for r,q in zip(L,R):
            T[r[2]+(' 受理' if q[0]==0 else ' 断る')]+=1
            if V or (r[2]=='良')!=(q[0]==0): print('  ',r[0],'/',r[1],r[2],*q)
        print(k,len({r[0] for r in L}),'種類',len(L),'本',dict(T))
