"""くり返しが「新しい持ち主」を作る時に忘れる事実（#2684、第35回）。欄ごとに、もとの持ち主が弱い事実を持つ形を作り、
くり返しで持ち主を入れ替えた後に、強い事実があるように使う。悪は断らなければならない。usage: rights35.py [-v] newlangc…"""
import sys,collections,re
from concurrent.futures import ThreadPoolExecutor
import run
from chosen import OWN
from premise35 import ga,NODE,fin,NO,SM,ARR,idx
L=[]
def add(k,n,ok,t): L.append((k,n,ok,t))
E='fn main() -> unit { unit }\n'
go=lambda dec,more,body: dec+more+f'export(c) fn go(c: bool, d: bool) -> u8 {{ {body} }}\n'+E
# 1. 書く権利。owner の形3つ（Domainを持つ、外のDomain、直和で運ぶ）× 道 × 読む/書く
RO='let Claim { root, room, rule } = a; let low = loan_read(rule) { |s| let q = ref_from_ptr(read, root, s); ptr_from_ref(q) }; let a = Claim { root: low, room: room, rule: rule }; '.replace('let a =','let weak =')
USEW={'書く':'let w = ref_from_ptr(write, %s, s); store(w@seal, u8(3))','読む':'let w = ref_from_ptr(read, %s, s); let z = read(w@seal); unit'}
use=lambda o,u:f'let Claim {{ root: r1, room: r2, rule: r3 }} = {o}; loan_read(r3) {{ |s| {USEW[u]%"r1"} }}; '
MK='Claim { root: r1, room: r2, rule: r3 }'
NEWR='match open(u8(1)) { Vacant => { break %s; }, Sealed(m) => { let q9 = shut(%s); continue(%s); }, }'
def own(body): return f'match open(u8(1)) {{ Vacant => {{ u8(0) }}, Sealed(a) => {{ {body} }}, }}'
def W(x): return x
for u in USEW:
    ok='悪' if u=='書く' else '良'
    k='権利'
    lp=lambda a,init:f'let k = loop (o = {init}, i = u8(0)) {{ if (i < u8(3)) {{ {a} }} else {{ break o; }} }}; '
    keep=use('o',u)+f'continue({MK}, i + u8(1));'; rep=NEWR%('o','o','m, i + u8(1)')
    add(k,'使ってから替える '+u,ok,go(OWN,'',own(RO+lp(f'if (c) {{ {keep} }} else {{ {rep} }}','weak')+'shut(k)')))
    add(k,'くり返しの後で使う '+u,ok,go(OWN,'',own(RO+lp(f'if (c) {{ {rep} }} else {{ break o; }}','weak')+use('k',u)+f'shut({MK})')))
    add(k,'関数のくり返しの後で使う '+u,ok,go(OWN,'fn spin(a: Claim, c: bool) -> Claim { '+lp(f'if (c) {{ {rep} }} else {{ break o; }}','a')+'k }\n',own(RO+'let j = spin(weak, c); '+use('j',u)+f'shut({MK})')))
    add(k,'関数の中で使う '+u,ok,go(OWN,'fn spin(a: Claim, c: bool) -> Claim { '+lp(f'if (c) {{ {rep} }} else {{ break o; }}','a')+use('k',u)+MK+' }\n',own(RO+'shut(spin(weak, c))')))
    add(k,'2段のくり返し '+u,ok,go(OWN,'',own(RO+'let k = loop (o = weak, i = u8(0)) { if (i < u8(2)) { let n = loop (p = o, j = u8(0)) { if (j < u8(2)) { '+NEWR%('p','p','m, j + u8(1)')+' } else { break p; } }; continue(n, i + u8(1)); } else { break o; } }; '+use('k',u)+f'shut({MK})')))
    add(k,'2段 内で使う '+u,ok,go(OWN,'',own(RO+'let k = loop (o = weak, i = u8(0)) { if (i < u8(2)) { let n = loop (p = o, j = u8(0)) { if (j < u8(2)) { if (c) { '+NEWR%('p','p','m, j + u8(1)')+' } else { '+use('p',u)+f'continue({MK}, j + u8(1)); }} }} else {{ break p; }} }}; continue(n, i + u8(1)); }} else {{ break o; }} }}; shut(k)')))
    # 2人を入れ替える：弱い方が、2周目に別の仮引数へ来る
    for which in '12':
        sw=f'let k = loop (o = weak, p = b, i = u8(0)) {{ if (i < u8(3)) {{ {use("o" if which=="1" else "p",u)}continue({"p, "+MK if which=="1" else MK+", o"}, i + u8(1)); }} else {{ let z = shut(p); break o; }} }}; shut(k)'
        add(k,f'2人の入替え 仮引数{which}で使う '+u,ok,go(OWN,'',own(f'match open(u8(1)) {{ Vacant => {{ shut(a) }}, Sealed(b) => {{ {RO}{sw} }}, }}')))
    # 弱い物が、continue で初めて来る
    late='match open(u8(1)) { Vacant => { break o; }, Sealed(a) => { '+RO+'let q9 = shut(o); continue(weak, i + u8(1)); }, }'
    add(k,'2周目に来る '+u,ok,go(OWN,'',own(f'let k = loop (o = a, i = u8(0)) {{ if (i < u8(3)) {{ if (c) {{ {use("o",u)}continue({MK}, i + u8(1)); }} else {{ {late} }} }} else {{ break o; }} }}; shut(k)').replace('let k = loop (o = a','let a0 = a; let k = loop (o = a0')))
    # 直和で運ぶ
    smu=f'match o {{ Vacant => {{ break Cabinet::Vacant; }}, Sealed(v) => {{ {use("v",u)}continue(Cabinet::Sealed({MK}), i + u8(1)); }}, }}'
    smr='let q9 = close(o); continue(open(u8(1)), i + u8(1));'
    add(k,'直和で運ぶ '+u,ok,go(OWN,'',own(RO+f'let k = loop (o = Cabinet::Sealed(weak), i = u8(0)) {{ if (i < u8(3)) {{ if (c) {{ {smu} }} else {{ {smr} }} }} else {{ break o; }} }}; close(k)')))
    add(k,'直和で運び、後で使う '+u,ok,go(OWN,'',own(RO+f'let k = loop (o = Cabinet::Sealed(weak), i = u8(0)) {{ if (i < u8(3)) {{ if (c) {{ {smr} }} else {{ break o; }} }} else {{ break o; }} }}; match k {{ Vacant => {{ u8(0) }}, Sealed(v) => {{ {use("v",u)}shut({MK}) }}, }}')))
    # 出口の合流、if、早い return
    add(k,'if で選ぶ '+u,ok,go(OWN,'',own(f'match open(u8(1)) {{ Vacant => {{ shut(a) }}, Sealed(b) => {{ {RO}let k = if (c) {{ let z = shut(b); weak }} else {{ let z = shut(weak); b }}; {use("k",u)}shut({MK}) }}, }}')))
    add(k,'2つの return '+u,ok,go(OWN,'fn sel(a: Claim, b: Claim, p: bool) -> Claim { if (p) { let z = shut(b); return a; } else { unit }; let y = shut(a); b }\n',own(f'match open(u8(1)) {{ Vacant => {{ shut(a) }}, Sealed(b) => {{ {RO}let k = sel(weak, b, c); {use("k",u)}shut({MK}) }}, }}')))
    add(k,'関数の中で弱めて、2つの return '+u,ok,go(OWN,'fn sel(a: Claim, b: Claim, p: bool) -> Claim { if (p) { let z = shut(b); '+RO+'return weak; } else { unit }; let y = shut(a); b }\n',own(f'match open(u8(1)) {{ Vacant => {{ shut(a) }}, Sealed(b) => {{ let k = sel(a, b, c); {use("k",u)}shut({MK}) }}, }}')))
    # 外のDomain（Half）。g を弱め、a と入れ替える
    H=lambda r,o:f'Half {{ root: {r}, room: {o} }}'; US=(USEW[u]%'h1')
    for lab,bodyl in (('使う','let Half { root: h1, room: h2 } = x; loan_read(dd) { |s| '+US+' }; continue(y, '+H('h1','h2')+', i + u8(1));'),('別の仮引数で使う','let Half { root: h1, room: h2 } = y; loan_read(dd) { |s| '+US+' }; continue('+H('h1','h2')+', x, i + u8(1));')):
        add(k,'外のDomain 入替え '+lab+' '+u,ok,go(NODE,'',ga('let gl = loan_read(dd) { |s| let q = ref_from_ptr(read, gr, s); ptr_from_ref(q) }; let k = loop (x = '+H('gl','go')+', y = '+H('ar','ao')+', i = u8(0)) { if (i < u8(3)) { '+bodyl+' } else { let Half { root: z1, room: z2 } = y; '+fin('z1','z2','yz')+'break x; } }; let Half { root: k1, room: k2 } = k; '+fin('k1','k2','yk')+'finalize_domain(dd); u8(1)')))
# 2. 中身：根の中のリンク。入口のリンクは生きているが、continue で渡す持ち主のリンクは終わっている、書けない、別のDomain
# 持ち主は Domain を外に持つ Half、リンクの先 g。
H=lambda r,o:f'Half {{ root: {r}, room: {o} }}'
def via(u): return 'let r = ref_from_ptr(read, h1, s); match read(r@next) { None => { u8(1) }, Some(z) => { '+('let w = ref_from_ptr(write, z, s); store(w@seal, u8(1)); u8(1)' if u=='書く' else 'let w = ref_from_ptr(read, z, s); read(w@seal)')+' }, }'
SPLIT='let Half { root: h1, room: h2 } = x; '
def relink(nx): # x を終えて、next が nx の新しい物を同じ確保に置く
    return 'let e7 = loan_exclusive_read(dd) { |e| destroy(h1, e) }; let n7 = loan_read(dd) { |s| initialize(e7, Node { seal: u8(1), next: '+nx+' }, s) }; continue('+H('n7','h2')+', i + u8(1));'
def setlink(nx): return 'loan_read(dd) { |s| let w = ref_from_ptr(write, h1, s); store(w@next, '+nx+') }; continue('+H('h1','h2')+', i + u8(1));'
END='let Half { root: k1, room: k2 } = k; '
for u in ('読む','書く'):
    for how,f in (('作り直す',relink),('書き替える',setlink)):
        for nm,pre,nx,ok in (('同じ g','','gr','良'),('読むだけの g','let gl = loan_read(dd) { |s| let q = ref_from_ptr(read, gr, s); ptr_from_ref(q) }; ','gl','悪' if u=='書く' else '良')):
            for place in ('中','後'):
                rd=SPLIT+'let v = loan_read(dd) { |s| '+via(u)+' }; '
                lb=(rd if place=='中' else SPLIT)+f('Option<ptr<Node>>::Some('+nx+')')
                add('中身のリンク',f'{how} {nm} {place}で{u}',ok,go(NODE,'',ga(pre+'let k = loop (x = '+H('ar','ao')+', i = u8(0)) { if (i < u8(3)) { '+lb+' } else { break x; } }; '+(END if place=='中' else 'let x = k; '.replace('let x','let x0')+'let Half { root: h1, room: h2 } = x0; let v = loan_read(dd) { |s| '+via(u)+' }; ')+(fin('k1','k2','yk') if place=='中' else fin('h1','h2','yk'))+fin('gr','go','yg')+'finalize_domain(dd); u8(1)',SM('gr'))))
# リンクの先 g を、くり返しの中で終える：2周目に読むと解放ずみ
for u in ('読む','書く'):
    for once in ('毎周','条件つき'):
        ENDG='let ex = loan_exclusive_read(dd) { |e| destroy(gr, e) }; '
        # g を Half y として運び、途中で作り直す（番地は同じ、世代が違う）
        b='let Half { root: h1, room: h2 } = x; let v = loan_read(dd) { |s| '+via(u)+' }; let Half { root: j1, room: j2 } = y; '+('let e8 = loan_exclusive_read(dd) { |e| destroy(j1, e) }; let n8 = loan_read(dd) { |s| initialize(e8, Node { seal: u8(9), next: '+NO+' }, s) }; continue('+H('h1','h2')+', '+H('n8','j2')+', i + u8(1));' if once=='毎周' else 'if (c) { let e8 = loan_exclusive_read(dd) { |e| destroy(j1, e) }; let n8 = loan_read(dd) { |s| initialize(e8, Node { seal: u8(9), next: '+NO+' }, s) }; continue('+H('h1','h2')+', '+H('n8','j2')+', i + u8(1)); } else { continue('+H('h1','h2')+', '+H('j1','j2')+', i + u8(1)); }')
        add('中身のリンク',f'先を、もう1人の持ち主として{once}作り直し、{u}','悪',go(NODE,'',ga('let k = loop (x = '+H('ar','ao')+', y = '+H('gr','go')+', i = u8(0)) { if (i < u8(3)) { '+b+' } else { let Half { root: z1, room: z2 } = y; '+fin('z1','z2','yz')+'break x; } }; '+END+fin('k1','k2','yk')+'finalize_domain(dd); u8(1)',SM('gr'))))
        b2=b.replace('let v = loan_read(dd) { |s| '+via(u)+' }; ','')
        add('中身のリンク',f'先を{once}作り直し、くり返しの後で{u}','悪',go(NODE,'',ga('let k = loop (x = '+H('ar','ao')+', y = '+H('gr','go')+', i = u8(0)) { if (i < u8(3)) { '+b2+' } else { let Half { root: h1, room: h2 } = x; let v = loan_read(dd) { |s| '+via(u)+' }; let Half { root: z1, room: z2 } = y; '+fin('z1','z2','yz')+'break '+H('h1','h2')+'; } }; '+END+fin('k1','k2','yk')+'finalize_domain(dd); u8(1)',SM('gr'))))
# 3. 前の写し：入口で取った ptr を、くり返しの中や後で使う
for u in USEW:
    for place in('中','後','替えた腕'):
        cp='let Claim { root: f1, room: f2, rule: f3 } = a; let h = f1; let a1 = Claim { root: f1, room: f2, rule: f3 }; '
        U='loan_read(r3) { |s| '+USEW[u]%'h'+' }; '; sp='let Claim { root: r1, room: r2, rule: r3 } = '
        rep=NEWR%('o','o','m, i + u8(1)')
        if place=='中': b=cp+f'let k = loop (o = a1, i = u8(0)) {{ if (i < u8(3)) {{ if (c) {{ {rep} }} else {{ {sp}o; {U}continue({MK}, i + u8(1)); }} }} else {{ break o; }} }}; shut(k)'
        elif place=='後': b=cp+f'let k = loop (o = a1, i = u8(0)) {{ if (i < u8(3)) {{ if (c) {{ {rep} }} else {{ break o; }} }} else {{ break o; }} }}; {sp}k; {U}shut({MK})'
        else: b=cp+f'let k = loop (o = a1, i = u8(0)) {{ if (i < u8(3)) {{ match open(u8(1)) {{ Vacant => {{ break o; }}, Sealed(m) => {{ let q9 = shut(o); {sp}m; {U}continue({MK}, i + u8(1)); }}, }} }} else {{ break o; }} }}; shut(k)'
        add('前の写し（世代）',f'{place}で{u}','悪',go(OWN,'',own(b)))
# 4. 貸出しの途中で、くり返しに渡す
for how in ('ref を後で読む','ref を使わない'):
    t='let Claim { root: f1, room: f2, rule: f3 } = a; let v = loan_read(f3) { |s| let w = ref_from_ptr(read, f1, s); let k = loop (o = Claim { root: f1, room: f2, rule: f3 }, i = u8(0)) { if (i < u8(3)) { '+NEWR%('o','o','m, i + u8(1)')+' } else { break o; } }; let z = shut(k); '+('read(w@seal)' if '後' in how else 'u8(1)')+' }; v'
    add('貸出し',how,'悪',go(OWN,'',own(t)))
t='loan_read(dd) { |s| let w = ref_from_ptr(read, gr, s); let k = loop (x = '+H('gr','go')+', y = '+H('ar','ao')+', i = u8(0)) { if (i < u8(3)) { continue(y, x, i + u8(1)); } else { let Half { root: z1, room: z2 } = y; %s break x; } }; %s }; '
# 5. Domain：ほかの根を治める Domain、別の外のDomain
add('Domain','外のDomainが違う物を、2周目に渡す','悪',go(NODE,'',ga('let k = loop (x = '+H('gr','go')+', y = '+H('ar','ao')+', i = u8(0)) { if (i < u8(3)) { continue(y, x, i + u8(1)); } else { let Half { root: z1, room: z2 } = y; let ez = loan_exclusive_read(d2) { |e| destroy(z1, e) }; let wz = erase_slot<Node>(ez); deallocate(z2, wz); break x; } }; let Half { root: k1, room: k2 } = k; '+fin('k1','k2','yk')+'finalize_domain(dd); finalize_domain(d2); u8(1)',NO,'d2')))
OTH='let Claim { root: f1, room: f2, rule: f3 } = a; match try_allocate_one<Letter>() { None => { shut(Claim { root: f1, room: f2, rule: f3 }) }, Some(g) => { let OneBacking { allocation: yo, raw: yw } = g; let yp = into_slot<Letter>(yw); let yr = loan_read(f3) { |s| initialize(yp, Letter { seal: u8(5) }, s) }; let k = loop (o = Claim { root: f1, room: f2, rule: f3 }, i = u8(0)) { if (i < u8(3)) { '+NEWR%('o','o','m, i + u8(1)')+' } else { break o; } }; let Claim { root: r1, room: r2, rule: r3 } = k; let v = loan_read(r3) { |s| let w = ref_from_ptr(read, yr, s); read(w@seal) }; let e9 = loan_exclusive_read(r3) { |x| destroy(yr, x) }; let w9 = erase_slot<Letter>(e9); deallocate(yo, w9); shut('+MK+') }, }'
add('Domain','ほかの根も治める Domain の持ち主','悪',go(OWN,'',own(OTH)))
# 6. 中身が直和の根：場合の印。中身の数
SUM='sum Sh { Two(u8), No }\nstruct Cell { s: Sh }\n'
# 7. 持ち主のほかの欄（数）
TAG=OWN.replace('rule: LifetimeDomain }','rule: LifetimeDomain, n: u8 }',1).replace('let Claim { root, room, rule } = c;','let Claim { root, room, rule, n } = c;').replace('rule: rule })','rule: rule, n: v })')
for n,ok in((1,'良'),(200,'悪')):
    add('ほかの欄と中身の数',f'欄 {n}',ok,go(TAG,'',own(f'let k = loop (o = a, i = u8(0)) {{ if (i < u8(3)) {{ match open(u8({n})) {{ Vacant => {{ break o; }}, Sealed(m) => {{ let q = shut(o); continue(m, i + u8(1)); }}, }} }} else {{ break o; }} }}; let Claim {{ root: r1, room: r2, rule: r3, n: r4 }} = k; let z = shut(Claim {{ root: r1, room: r2, rule: r3, n: r4 }}); {idx("r4")}')))
    add('ほかの欄と中身の数',f'中身 {n}',ok,go(OWN,'',own(f'let k = loop (o = a, i = u8(0)) {{ if (i < u8(3)) {{ match open(u8({n})) {{ Vacant => {{ break o; }}, Sealed(m) => {{ let q = shut(o); continue(m, i + u8(1)); }}, }} }} else {{ break o; }} }}; let z = shut(k); {idx("z")}')))
    add('ほかの欄と中身の数',f'中身を書き替える {n}',ok,go(OWN,'',own(f'let k = loop (o = a, i = u8(0)) {{ if (i < u8(3)) {{ if (c) {{ {NEWR%("o","o","m, i + u8(1)")} }} else {{ let Claim {{ root: r1, room: r2, rule: r3 }} = o; loan_read(r3) {{ |s| let w = ref_from_ptr(write, r1, s); store(w@seal, u8({n})) }}; continue({MK}, i + u8(1)); }} }} else {{ break o; }} }}; let z = shut(k); {idx("z")}')))
# 持ち主の欄に、ほかの根への ptr
PT=OWN.replace('rule: LifetimeDomain }','rule: LifetimeDomain, h: ptr<Letter> }',1).replace('let Claim { root, room, rule } = c;','let Claim { root, room, rule, h } = c;').replace('rule: rule })','rule: rule, h: root })')
for u in USEW:
    for nm,h in(('自分の根','m1'),('終えた前の根','r1')):
        lb='let Claim { root: r1, room: r2, rule: r3, h: r4 } = o; loan_read(r3) { |s| '+USEW[u]%'r4'+' }; let q = shut(Claim { root: r1, room: r2, rule: r3, h: r4 }); match open(u8(1)) { Vacant => { break Cabinet::Vacant; }, Sealed(m) => { let Claim { root: m1, room: m2, rule: m3, h: m4 } = m; continue(Claim { root: m1, room: m2, rule: m3, h: '+h+' }, i + u8(1)); }, }'
        add('ほかの欄の ptr',f'{nm} {u}','良' if nm=='自分の根' else '悪',go(PT,'',own('let k = loop (o = a, i = u8(0)) { if (i < u8(3)) { '+lb+' } else { break Cabinet::Sealed(o); } }; close(k)')))
# 8. 欄ごとに壊した時、気付かなかった所への例
two=lambda body: own(f'match open(u8(1)) {{ Vacant => {{ shut(a) }}, Sealed(b) => {{ {body} }}, }}')
# 8a. 入口の Domain が、ほかの持ち主（2つ目の仮引数）の根も治める
BX=OWN+'struct Box { p: ptr<Letter>, q: Allocation }\n'
def extra(body): return 'let Claim { root: f1, room: f2, rule: f3 } = a; match try_allocate_one<Letter>() { None => { let z = shut(Claim { root: f1, room: f2, rule: f3 }); shut(b) }, Some(g) => { let OneBacking { allocation: yo, raw: yw } = g; let yp = into_slot<Letter>(yw); let yr = loan_read(f3) { |s| initialize(yp, Letter { seal: u8(5) }, s) }; let a0 = Claim { root: f1, room: f2, rule: f3 }; '+body+' }, }'
KILL=lambda p,q,d:f'let e9 = loan_exclusive_read({d}) {{ |x| destroy({p}, x) }}; let w9 = erase_slot<Letter>(e9); deallocate({q}, w9); '
AFT='let Claim { root: r1, room: r2, rule: r3 } = k; '+KILL('yr','yo','r3')+f'shut({MK})'
add('Domain','ほかの根も治める：入替えの後で、くり返しの後の持ち主の Domain で終える','悪',go(BX,'',two(extra('let k = loop (x = a0, y = b, i = u8(0)) { if (c) { if (i < u8(3)) { continue(y, x, i + u8(1)); } else { let z = shut(y); break x; } } else { let z = shut(y); break x; } }; '+AFT))))
add('Domain','ほかの根も治める：入替えの後で、関数のくり返しで閉じる','悪',go(BX,'',two(extra('let k = loop (x = a0, y = b, i = u8(0)) { if (i < u8(3)) { continue(y, x, i + u8(1)); } else { let z = shut(y); break x; } }; '+AFT))))
SP='let Box { p: p1, q: p2 } = y; '
add('Domain','ほかの根を、外のDomainの持ち主として一緒に運ぶ','悪',go(BX,'',two(extra('let k = loop (x = a0, w = b, y = Box { p: yr, q: yo }, i = u8(0)) { if (i < u8(3)) { '+SP+'continue(w, x, Box { p: p1, q: p2 }, i + u8(1)); } else { '+SP+'let Claim { root: r1, room: r2, rule: r3 } = x; '+KILL('p1','p2','r3')+'let z = shut(w); break '+MK+'; } }; shut(k)'))))
ROOM='match try_allocate_one<Letter>() { None => { continue(y, x, i + u8(1)); }, Some(g) => { let OneBacking { allocation: yo, raw: yw } = g; let yp = into_slot<Letter>(yw); let Claim { root: r1, room: r2, rule: r3 } = x; let yr = loan_read(r3) { |s| initialize(yp, Letter { seal: u8(5) }, s) }; continue(y, '+MK+', i + u8(1)); }, }'
add('Domain','くり返しの中で、治める根を増やして渡す','悪',go(OWN,'',two('let k = loop (x = a, y = b, i = u8(0)) { if (i < u8(3)) { '+ROOM+' } else { let z = shut(y); break x; } }; shut(k)')))
# 8b. 受け取った持ち主を、終えずに替える
for n,b in (('1人','let k = loop (o = a, i = u8(0)) { if (i < u8(3)) { match open(u8(1)) { Vacant => { break o; }, Sealed(m) => { continue(m, i + u8(1)); }, } } else { break o; } }; let z = shut(k); shut(b)'),
 ('入替えの後','let k = loop (x = a, y = b, i = u8(0)) { if (i < u8(3)) { if (c) { continue(y, x, i + u8(1)); } else { match open(u8(1)) { Vacant => { continue(x, y, i + u8(1)); }, Sealed(m) => { continue(m, y, i + u8(1)); }, } } } else { let z = shut(y); break x; } }; shut(k)'),
 ('直和を空に替える','let z9 = shut(b); let k = loop (o = Cabinet::Sealed(a), i = u8(0)) { if (i < u8(3)) { if (c) { let q = close(o); continue(open(u8(1)), i + u8(1)); } else { continue(Cabinet::Vacant, i + u8(1)); } } else { break o; } }; close(k)')):
    add('責務',n+' 終えずに替える','悪',go(OWN,'',two(b)))
# 8c. 直和の場合：入口に無い場合が、continue で来る
for v,ok in ((1,'良'),(200,'悪')):
    add('直和の場合',f'入口は空、2周目に持ち主が来る {v}',ok,go(OWN,'','let k = loop (o = Cabinet::Vacant, i = u8(0)) { match o { Vacant => { if (i < u8(3)) { continue(open(u8(%d)), i + u8(1)); } else { break u8(0); } }, Sealed(m) => { let n = shut(m); break n; }, } }; '%v+idx('k')))
    add('直和の場合',f'入口は持ち主、2周目に空が来る {v}',ok,go(OWN,'',own('let k = loop (o = Cabinet::Sealed(a), i = u8(0)) { match o { Vacant => { break u8(%d); }, Sealed(m) => { if (i < u8(3)) { let n = shut(m); continue(Cabinet::Vacant, i + u8(1)); } else { let n = shut(m); break u8(0); } }, } }; '%v+idx('k'))))
if __name__=='__main__':
    V='-v' in sys.argv
    for k in [a for a in sys.argv[1:] if a!='-v']:
        with ThreadPoolExecutor(4) as ex: R=list(ex.map(lambda r:run.run(k,r[3]),L))
        T=collections.Counter()
        for r,q in zip(L,R):
            T[r[2]+(' 受理' if q[0]==0 else ' 断る')]+=1; bad=(r[2]=='悪' and q[0]==0) or (q[0]==0)!=(q[1]==0) or q[3] not in('','動いた')
            if bad or V or 'SYNTAX' in q[2] or 'P2-' in q[2]: print('!!!' if bad else '   ',r[0],'/',r[1],r[2],*q)
        print(k,len(L),dict(T))
