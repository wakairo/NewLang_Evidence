"""持ち主を作る・合流させる処理 × 持ち主が運ぶ欄の表（#2687、F）。1つの欄だけが違う組を作り、処理の後でその欄を使う。
悪はどの版も断る。良は通ってほしい（断る物は理由を出す）。通った物は run.py が ASan+UBSan で動かす。
usage: fields35.py [-v] newlangc…"""
import sys,collections
from concurrent.futures import ThreadPoolExecutor
V='-v' in sys.argv; K=[a for a in sys.argv[1:] if a!='-v']; ME=__name__=='__main__'; sys.argv=['x']; import run
DEC='''struct Bead { mark: u8 }
struct Letter { seal: u8, next: Option<ptr<Bead>> }
struct Claim { root: ptr<Letter>, room: Allocation, rule: LifetimeDomain, tag: u8 }
sum Cabinet { Vacant, Sealed(Claim), }
fn shut(c: Claim) -> u8 { let Claim { root, room, rule, tag } = c;
    let old = loan_read(rule) { |s| let r = ref_from_ptr(read, root, s); read(r@seal) };
    let empty = loan_exclusive_read(rule) { |e| destroy(root, e) }; let raw = erase_slot<Letter>(empty); finalize_domain(rule); deallocate(room, raw); old }
fn open(v: u8) -> Cabinet { match try_allocate_one<Letter>() { None => { Cabinet::Vacant }, Some(grant) => {
    let OneBacking { allocation: room, raw } = grant; let place = into_slot<Letter>(raw); let rule = lifetime_domain();
    let root = loan_read(rule) { |s| initialize(place, Letter { seal: v, next: Option<ptr<Bead>>::None }, s) };
    Cabinet::Sealed(Claim { root: root, room: room, rule: rule, tag: u8(1) }) }, } }
fn pass0(c: Claim) -> Claim { c }
fn close(c: Cabinet) -> u8 { match c { Vacant => { u8(0) }, Sealed(k) => { shut(k) }, } }
fn pick0(a: Claim, b: Claim, c: bool) -> Claim { if (c) { let q = shut(b); return a; } else { let q = shut(a); return b; } }
'''
SP=lambda o,n:f'let Claim {{ root: {n}1, room: {n}2, rule: {n}3, tag: {n}4 }} = {o}; '
CL=lambda a,b,c,d:f'Claim {{ root: {a}, room: {b}, rule: {c}, tag: {d} }}'
ALL=lambda n:CL(*(n+i for i in'1234'))
IDX=lambda x,i:f'let t{i} = Array<u8,4> {{ u8(1), u8(2), u8(3), u8(0) }}; let g{i} = loan_read(t{i}) {{ |q| read(element(array_span(q), usize({x}))) }}; '
# 処理：(本文。a と b を受けて k を作る。{B}＝選ばなかった方を終える文), 同じ持ち主のままか, 中身と ptr を作り直すか, 外のbを先に終えるか)
CH=lambda x,y:(x,y)
P={
 '作り直さず組み直す':('let q0 = shut(b); '+SP('a','m')+f'let k = {ALL("m")}; ',1,0),
 '終えて初期化':('let q0 = shut(b); '+SP('a','m')+'let e0 = loan_exclusive_read(m3) { |e| destroy(m1, e) }; let n1 = loan_read(m3) { |s| initialize(e0, Letter { seal: u8(1), next: Option<ptr<Bead>>::None }, s) }; '+f'let k = {CL("n1","m2","m3","m4")}; ',0,1),
 '関数に渡して返す':('let q0 = shut(b); let k = pass0(a); ',1,0),
 '直和に入れて出す':('let q0 = shut(b); let box = Cabinet::Sealed(a); let k0 = match box { Vacant => { return u8(0); }, Sealed(m) => { m }, }; let k = k0; ',1,0),
 'if の合流':('let k = if (c) { let q0 = shut(b); a } else { let q1 = shut(a); b }; ',0,0),
 'match の合流':('let sel = if (c) { Option<u8>::None } else { Option<u8>::Some(u8(1)) }; let k = match sel { None => { let q0 = shut(b); a }, Some(z) => { let q1 = shut(a); b }, }; ',0,0),
 '直和で合流（1人だけ）':('let kk = if (c) { let q0 = shut(b); Cabinet::Sealed(a) } else { let q1 = shut(a); let q2 = shut(b); Cabinet::Vacant }; let k = match kk { Vacant => { return u8(0); }, Sealed(m) => { m }, }; ',1,0),
 '2つの return':('let k = pick0(a, b, c); ',0,0),
 '2つの break':('let k = loop (i = u8(0)) { if (c) { let q0 = shut(b); break a; } else { let q1 = shut(a); break b; } }; ',0,0),
 'continue で替える':('let y0 = Cabinet::Sealed(a); let k0 = loop (o = Cabinet::Sealed(b), y = y0, i = u8(0)) { if (c && i < u8(1)) { let q0 = close(o); continue(y, Cabinet::Vacant, i + u8(1)); } else { let q1 = close(y); break o; } }; let k = match k0 { Vacant => { return u8(0); }, Sealed(m) => { m }, }; ',0,0),
 'continue で替える struct':('let k = loop (o = b, y = Cabinet::Sealed(a), i = u8(0)) { match y { Vacant => { break o; }, Sealed(m) => { if (c) { let q0 = shut(o); continue(m, Cabinet::Vacant, i); } else { let q1 = shut(m); break o; } }, } }; ',0,0),
}
OPN=lambda body:f'match open(u8(1)) {{ Vacant => {{ u8(0) }}, Sealed(a0) => {{ match open(u8(1)) {{ Vacant => {{ shut(a0) }}, Sealed(b0) => {{ {body} }}, }} }}, }}'
R0=SP('a0','a')+SP('b0','b')
WEAK='let a5 = loan_read(a3) { |s| let q = ref_from_ptr(read, a1, s); ptr_from_ref(q) }; '
def mk(a=('a1','a2','a3','a4'),b=('b1','b2','b3','b4')): return f'let a = {CL(*a)}; let b = {CL(*b)}; '
PUT=lambda v:f'loan_read(a3) {{ |s| let w = ref_from_ptr(write, a1, s); store(w@seal, u8({v})) }}; '
USE=lambda m,f,root='k1',d='k3':SP('k','k')+f'let v = loan_read({d}) {{ |s| let w = ref_from_ptr({m}, {root}, s); {f} }}; '
END=f'let z = shut({ALL("k")}); '
RD='read(w@seal)'; WR='store(w@seal, u8(2)); u8(1)'
L=[]
def add(p,f,w,ok,body): L.append((p,f,w,ok,DEC+(HD if p.startswith('HeapArray') else '')+f'export(c) fn go(c: bool, d: bool) -> u8 {{ {body} }}\nfn main() -> unit {{ unit }}\n'))
for p,(t,same,new) in P.items():
    o=lambda f,w,ok,b:add(p,f,w,ok,OPN(b))
    o('書く権利','もとの ptr','良',R0+mk()+t+USE('write',WR)+END+'v')
    o('書く権利','読む ref からの ptr','良' if new else '悪',R0+WEAK+mk(a=('a5','a2','a3','a4'))+t+USE('write',WR)+END+'v')
    o('中身の数','1',  '良',R0+PUT(1)+mk()+t+USE('read',RD)+IDX('v',1)+END+'v')
    o('中身の数','200','良' if new else '悪',R0+PUT(200)+mk()+t+USE('read',RD)+IDX('v',1)+END+'v')
    o('ほかの欄の数','1','良',R0+mk()+t+SP('k','k')+IDX('k4',1)+END+'z')
    o('ほかの欄の数','200','悪',R0+mk(a=('a1','a2','a3','u8(200)'))+t+SP('k','k')+IDX('k4',1)+END+'z')
    o('世代','新しい ptr','良',R0+mk()+t+USE('read',RD)+END+'v')
    o('世代','前の写し','良' if same else '悪',R0+mk()+t+USE('read',RD,root='a1')+END+'v')
    o('確保の同一性','同じ確保','良',R0+mk()+t+f'let z = shut(k); z')
    o('確保の同一性','相手の確保','悪',R0+mk(('a1','b2','a3','a4'),('b1','a2','b3','b4'))+t+f'let z = shut(k); z')
    o('Domain','自分の Domain','良',R0+mk()+t+USE('read',RD)+END+'v')
    o('Domain','相手の Domain','悪',R0+mk(('a1','a2','b3','a4'),('b1','b2','a3','b4'))+t+USE('read',RD)+END+'v')
    o('解放の責務','終える','良',R0+mk()+t+'let z = shut(k); z')
    o('解放の責務','終えない','悪',R0+mk()+t+'u8(1)')
    o('解放の責務','2度終える','悪',R0+mk()+t+SP('k','k')+END+f'let y = shut({ALL("k")}); z')
    o('貸出し','借りを終えてから','良',R0+f'let h = loan_read(a3) {{ |s| let w = ref_from_ptr(read, a1, s); read(w@seal) }}; '+mk()+t+'let z = shut(k); z')
    if 'return' not in t: o('貸出し','借りている間に','悪',R0+f'let z = loan_read(a3) {{ |s| let w = ref_from_ptr(read, a1, s); '+mk()+t+f'let h = read(w@seal); let y = shut(k); h }}; z')
    # 重なり：片方の ptr で書いた後、もう片方で読んだ古い値に頼る。相手は、処理の前の写し（同じ持ち主のままなら）、処理の後の写し、別の持ち主の根
    def ov(w,ok,al,d,ch='v < u8(4)'):
        b=SP('x0','x')+R0+mk()+t+SP('k','k')+f'let pa = {al}; let j = loan_read(k3) {{ |s| let r = ref_from_ptr(read, k1, s); let v = read(r@seal); if (v < u8(4)) {{ '
        st=f'let w = ref_from_ptr(write, pa, s); store(w@seal, u8(200)); ' if d=='k3' else 'let y = loan_read(x3) { |s2| let w = ref_from_ptr(write, pa, s2); store(w@seal, u8(200)); u8(1) }; '
        b+=st+'let u = read(r@seal); '+IDX('u',7)+'g7 } else { u8(0) } }; '+END+f'let zx = shut({ALL("x")}); j'
        q=OPN(b).replace('Vacant => { u8(0) }, Sealed(a0)','Vacant => { shut(x0) }, Sealed(a0)',1).replace('Vacant => { shut(a0) }','Vacant => { let q9 = shut(x0); shut(a0) }',1).replace('return u8(0);',f'let q8 = shut({ALL("x")}); return u8(0);')
        add(p,'重なり',w,ok,'match open(u8(1)) { Vacant => { u8(0) }, Sealed(x0) => { '+q+' }, }')
    ov('別の持ち主の根に書く','良','x1','x3'); ov('自分の根に、後の写しで書く','悪','k1','k3')
    if same: ov('自分の根に、前の写しで書く','悪','a1','k3')
    # 隣の欄の数と、中身の数を、別の道から組む：tag は中身と同じ、と中で保たれていても、合流の後で片方だけを確かめて、もう片方を使わない
    o('欄どうしの関係','使う方を確かめる','良',R0+PUT(3)+mk(a=('a1','a2','a3','u8(3)'))+t+USE('read',RD)+'let j = if (v < u8(4)) { '+IDX('v',7)+'g7 } else { u8(0) }; '+END+'j')
    o('欄どうしの関係','隣の欄を確かめて中身を使う','良' if new else '悪',R0+PUT(200)+mk(a=('a1','a2','a3','u8(3)'))+t+USE('read',RD)+'let j = if (k4 < u8(4)) { '+IDX('v',7)+'g7 } else { u8(0) }; '+END+'j')
    # リンク：a の中身の next が指す玉 g を、使う前に終えるか後で終えるか
    for when in('使った後で終える','使う前に終える'):
        fin='let ge = loan_exclusive_read(gd) { |e| destroy(gp, e) }; let gr = erase_slot<Bead>(ge); deallocate(gm, gr); '
        t2=t
        if 'return u8(0)' in t: t2=t.replace('return u8(0);',fin+'finalize_domain(gd); return u8(0);')
        u=USE('read','read(w@next)')+'let j = match v { None => { u8(0) }, Some(x) => { loan_read(gd) { |s| let w = ref_from_ptr(read, x, s); read(w@mark) } }, }; '
        bad=when.startswith('使う前'); e2=fin+'finalize_domain(gd); '
        LK=''.join(f'loan_read({x}3) {{ |s| let w = ref_from_ptr(write, {x}1, s); store(w@next, Option<ptr<Bead>>::Some(gp)) }}; ' for x in 'ab'); body=R0+LK+mk()+t2+(fin+u+'finalize_domain(gd); ' if bad else u+e2)+END+'j'
        none=fin+'finalize_domain(gd); '
        add(p,'中身のリンク',when,'悪' if bad and not new else '良','match try_allocate_one<Bead>() { None => { u8(0) }, Some(gg) => { let OneBacking { allocation: gm, raw: gw } = gg; let gs = into_slot<Bead>(gw); let gd = lifetime_domain(); let gp = loan_read(gd) { |s| initialize(gs, Bead { mark: u8(1) }, s) }; '
          +OPN(body).replace('Vacant => { u8(0) }, Sealed(a0)',f'Vacant => {{ {none}u8(0) }}, Sealed(a0)').replace('Vacant => { shut(a0) }',f'Vacant => {{ {none}shut(a0) }}')+' }, }')
# HeapArray の持ち主。欄は、長さ（定数の長さと、関数の入口の n で確かめた長さ）、要素、ほかの欄、前の span、責務、貸出し
HD='''struct Jar { data: HeapArray<u8>, tag: u8 }
sum Shelf { Vacant, Sealed(Jar), }
fn junk(c: Jar) -> unit { let Jar { data, tag } = c; release_heap(data) }
fn pass(c: Jar) -> Jar { c }
fn pick(a: Jar, b: Jar, c: bool) -> Jar { if (c) { junk(b); return a; } else { junk(a); return b; } }
fn change(w: ref<write,Jar>, n: HeapArray<u8>) -> HeapArray<u8> { replace(w@data, n) }
'''
JS='let Jar { data: jd, tag: jt } = b; '
RP=lambda op:'let k = { let bb = a; '+JS+f'let old = loan_write(bb) {{ |w| {op} }}; release_heap(old); bb }}; '
HP={'組み直す':('junk(b); let Jar { data: md, tag: mt } = a; let k = Jar { data: md, tag: mt }; ','a'),
 '関数に渡して返す':('junk(b); let k = pass(a); ','a'),
 '直和に入れて出す':('junk(b); let box = Shelf::Sealed(a); let k = match box { Vacant => { return u8(0); }, Sealed(m) => { m }, }; ','a'),
 'replace':(RP('replace(w@data, jd)'),'b'),
 '関数の中で replace':(RP('change(w, jd)'),'b'),
 'くり返しの中で replace':('let Jar { data: jd, tag: jt } = b; let st = Shelf::Sealed(Jar { data: jd, tag: jt }); let k = { let bb = a; let w0 = loan_write(bb) { |w| match st { Vacant => { unit }, Sealed(m) => { let Jar { data: x1, tag: x2 } = m; let old = loop (i = u8(0)) { if (i < u8(2)) { store(w@tag, u8(1)); continue(i + u8(1)); } else { break i; } }; release_heap(replace(w@data, x1)) }, } }; bb }; ','b'),
 'if の合流':('let k = if (c) { junk(b); a } else { junk(a); b }; ','ab'),
 'match の合流':('let sel = if (c) { Option<u8>::None } else { Option<u8>::Some(u8(1)) }; let k = match sel { None => { junk(b); a }, Some(z) => { junk(a); b }, }; ','ab'),
 '直和で合流':('let kk = if (c) { junk(b); Shelf::Sealed(a) } else { junk(a); Shelf::Sealed(b) }; let k = match kk { Vacant => { return u8(0); }, Sealed(m) => { m }, }; ','ab'),
 '2つの return':('let k = pick(a, b, c); ','ab'),
 '2つの break':('let k = loop (i = u8(0)) { if (c) { junk(b); break a; } else { junk(a); break b; } }; ','ab'),
}
def ho(la,lb,ta,tb,body): return f'match try_heap_array<u8>({la}) {{ None => {{ u8(0) }}, Some(h1) => {{ match try_heap_array<u8>({lb}) {{ None => {{ release_heap(h1); u8(0) }}, Some(h2) => {{ let a = Jar {{ data: h1, tag: u8({ta}) }}; let b = Jar {{ data: h2, tag: u8({tb}) }}; {body} }}, }} }}, }}'
HE='junk(k); v'; U4='usize(4)'
AT=lambda i:f'let v = loan_read(k) {{ |s| read(element(array_span(s@data), {i})) }}; '
# 長さ4に3、長さ1に0 の組。組のままなら正しいが、入れ違えると範囲外
MD='let Jar { data: d1, tag: t1 } = a; let Jar { data: d2, tag: t2 } = b; '
MIX={'if の合流':MD+'let kt = if (c) { t1 } else { t2 }; let kd = if (c) { release_heap(d1); d2 } else { release_heap(d2); d1 }; ',
 'replace':'let kt = { let Jar { data: jd, tag: jt } = b; let bb = a; let old = loan_write(bb) { |w| replace(w@data, jd) }; release_heap(old); bb }; let Jar { data: kd, tag: kt2 } = kt; let kt = kt2; '.replace('let kt = {','let kq = {').replace('} = kt; let kt = kt2','} = kq; let kt = kt2'),
 '関数に渡して返す':MD+'let k = pass(Jar { data: d2, tag: t1 }); release_heap(d1); let Jar { data: kd, tag: kt } = k; ',
 '組み直す':MD+'let k = Jar { data: d2, tag: t1 }; release_heap(d1); let Jar { data: kd, tag: kt } = k; '}
for p,(t,src) in HP.items():
    o=lambda f,w,ok,*b:add('HeapArray '+p,f,w,ok,ho(*b))
    for n,x in('a',(1,U4)),('b',(U4,1)):
        la,lb=[y if y==U4 else 'usize(1)' for y in x]
        o('長さ','両方とも4' ,'良',U4,U4,1,1,t+AT('usize(3)')+HE) if n=='a' else None
        o('長さ',n+'だけが1','悪' if n in src else '良',la,lb,1,1,t+AT('usize(3)')+HE)
    PRE='let n = if (c) { usize(3) } else { usize(7) }; '
    for w,la,lb in('同じ n','n','n'),('n と、別の m','n','m'):
        L.append(('HeapArray '+p,'長さ（同じ数）',w,'良' if lb=='n' or src=='a' else '悪',DEC+HD+f'export(c) fn go(c: bool, d: bool) -> u8 {{ {PRE}let m = if (d) {{ usize(3) }} else {{ usize(7) }}; let i = if (d) {{ usize(2) }} else {{ usize(5) }}; if (i < n) {{ {ho(la,lb,1,1,t+AT("i")+HE)} }} else {{ u8(0) }} }}\nfn main() -> unit {{ unit }}\n'))
    wt='a' if 'a' in src or 'replace' in p else 'b'; J=SP
    TG='let Jar { data: kd, tag: kt } = k; '; EK='release_heap(kd); g1'
    o('ほかの欄の数','1','良',U4,U4,1,1,t+TG+IDX('kt',1)+EK); o('ほかの欄の数','200','悪',U4,U4,200,1,t+TG+IDX('kt',1)+EK)
    o('要素の数','確かめて使う','良',U4,U4,1,1,t+AT('usize(0)')+'let j = if (v < u8(4)) { '+IDX('v',1)+'g1 } else { u8(0) }; junk(k); j')
    o('要素の数','前に書いた200','悪',U4,U4,1,1,'let a9 = loan_read(a) { |s| u8(1) }; '+t+AT('usize(0)')+IDX('v',1)+HE)
    o('解放の責務','終える','良',U4,U4,1,1,t+'junk(k); u8(1)'); o('解放の責務','終えない','悪',U4,U4,1,1,t+'u8(1)'); o('解放の責務','2度終える','悪',U4,U4,1,1,t+'junk(k); junk(k); u8(1)')
    o('欄どうしの関係','長さを聞いて確かめる','良',U4,'usize(1)',3,0,t+'let Jar { data: kd, tag: kt } = k; let v = loan_read(kd) { |s| let q = array_span(s); if (usize(kt) < len(q)) { read(element(q, usize(kt))) } else { u8(0) } }; release_heap(kd); v')
    o('欄どうしの関係','数と長さを別の道から組む','悪',U4,'usize(1)',3,0,MIX.get(p,t+'let Jar { data: k8, tag: kt } = k; let kd = k8; ')+'let v = loan_read(kd) { |s| read(element(array_span(s), usize(kt))) }; release_heap(kd); v') if p in MIX else None
    if 'return' not in t:
        o('貸出し','借りを終えてから','良',U4,U4,1,1,'let z = loan_read(a) { |s| let q = array_span(s@data); u8(len(q)) }; '.replace('u8(len(q))','if (len(q) > usize(9)) { u8(1) } else { u8(2) }')+t+'junk(k); z')
        o('貸出し','借りている間に','悪',U4,U4,1,1,'let z = loan_read(a) { |s| let q = array_span(s@data); '+t+'junk(k); read(element(q, usize(0))) }; z')
# くり返しの外の HeapArray を、中で取り替える。入口で知った長さが、2周目、どの continue の後、くり返しの後に残らないか
def lp(w,ok,new,use,after='u8(1)',pre='',cc='continue(i + u8(1));',n='usize(4)'):
    g='match try_heap_array<u8>('+new+') { None => { '+cc+' }, Some(h2) => { release_heap(replace(w@data, h2)); '+cc+' }, }'
    bd=f'let v = loan_write(a) {{ |w| {pre}let last = loop (i = u8(0)) {{ if (i < u8(3)) {{ {use}{g} }} else {{ break i; }} }}; {after} }}; '
    L.append(('HeapArray くり返しの持ち回り','長さ',w,ok,DEC+HD+f'export(c) fn go(c: bool, d: bool) -> u8 {{ let n = {n}; let i0 = if (d) {{ usize(2) }} else {{ usize(5) }}; match try_heap_array<u8>(n) {{ None => {{ u8(0) }}, Some(h1) => {{ let a = Jar {{ data: h1, tag: u8(1) }}; {bd}junk(a); v }}, }} }}\nfn main() -> unit {{ unit }}\n'))
E3='let z = read(element(array_span(w@data), usize(3))); '; C2='if (c) { continue(i + u8(2)); } else { continue(i + u8(1)); }'
for nm,cc in('continue 1つ','continue(i + u8(1));'),('continue 2つ',C2):
    for w,ok,new in('同じ長さ','良','usize(4)'),('短い','悪','usize(1)'),('同じ n','良','n'):
        lp(f'中で使う {nm} {w}',ok,new,E3,cc=cc); lp(f'後で使う {nm} {w}',ok,new,'','read(element(array_span(w@data), usize(3)))',cc=cc)
    lp(f'前の len を後で使う {nm} 短い','悪','usize(1)','','if (i0 < m) { read(element(array_span(w@data), i0)) } else { u8(0) }','let m = len(array_span(w@data)); ',cc)
    lp(f'len を聞き直して後で使う {nm} 短い','良','usize(1)','','let q = array_span(w@data); if (i0 < len(q)) { read(element(q, i0)) } else { u8(0) }','let m = len(array_span(w@data)); ',cc)
if ME:
    for k in K:
        with ThreadPoolExecutor(4) as ex: R=list(ex.map(lambda t:run.run(k,t[4]),L))
        C=collections.Counter(); ps=list(dict.fromkeys(t[0] for t in L)); fs=list(dict.fromkeys(t[1] for t in L)); T={}
        for (p,f,w,ok,_),(q,l,g,r) in zip(L,R):
            C[ok+(' 受理' if q==0 else ' 断る')]+=1
            T.setdefault((p,f),[]).append({('悪',1):'×',('悪',0):'誤受理!',('良',0):'○',('良',1):'△'}[ok,int(q!=0)])
            if (ok=='悪' and q==0) or (r and r!='動いた') or (q==0)!=(l==0): print('!!!',p,f,w,ok,q,l,g,r)
            elif ok=='良' and q or V: print('  ',p,'/',f,'/',w,ok,q,g)
        print(k,len(L),dict(C)); print('| 処理 | '+' | '.join(fs)+' |')
        for p in ps: print('|',p,'|',' | '.join(''.join(T.get((p,f),['-'])) for f in fs),'|')
