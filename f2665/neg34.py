"""§18.1eの3形（腕の中で作る、変える、組み直す）を受理する規則への負例と対照。Mの案を読む前に、Fが自分で作った（第34回、#2657）。
lift33.py に無い壊れ方をねらう：退出の道、関数の境、外で共有するDomain、2つの根、入れ子の配列、部品ごとの選択、数の関係、番地の使い回し。
python3 neg34.py newlangc…   LABEL=1 で、条件を定数にした版の合否（印の確かめ）を出す"""
import sys,os,collections,re
from concurrent.futures import ThreadPoolExecutor
import run,lift33 as f
from lift33 import *
L=[]
def o(name,ok,body,more='',dec=OWN): L.append((name,ok,dec+(COMMON if 'struct Claim' in dec else '')+more+f'export(c) fn go(c: bool, d: bool) -> u8 {{ {two(body)} }}\nfn main() -> unit {{ unit }}\n'))
def g(name,ok,dec,body,more=''): L.append((name,ok,dec+more+f'export(c) fn go(c: bool, d: bool) -> u8 {{ {body} }}\nfn main() -> unit {{ unit }}\n'))
SP=lambda x:f'let Claim {{ root: {x}1, room: {x}2, rule: {x}3 }} = {x}; '
ABC=SP('a')+SP('b'); CA=CL('a1','a2','a3'); CB=CL('b1','b2','b3')
SH=lambda n,x:f'let {n} = shut({x}); '
# 新しい持ち主を腕の中で作る関数。失敗したら元の人を返す（確保の失敗の道も、正しい値を返す）
MADE='fn make(a: Claim, v: u8) -> Claim { match try_allocate_one<Letter>() { None => { a }, Some(g) => { let q = shut(a); '+MK('V').replace('u8(V)','v')+NEW()+' }, } }\n'
# REMAKE=1：確保をやめ、同じ場所に新しい根とDomainを作る（確保の match が無いので、今のmainでも定義が通る）
if 'LABEL' in os.environ or 'REMAKE' in os.environ: MADE='fn make(a: Claim, v: u8) -> Claim { '+OP('a')+'let e = loan_exclusive_read(rule) { |x| destroy(root, x) }; let w = erase_slot<Letter>(e); finalize_domain(rule); let fresh = lifetime_domain(); let i = into_slot<Letter>(w); let n = loan_read(fresh) { |s| initialize(i, Letter { seal: v }, s) }; Claim { root: n, room: room, rule: fresh } }\n'
# 1. 番地の使い回し、前の写し
H='let Claim { root: ar, room: ao, rule: ad } = a; let h = ar; let a = Claim { root: ar, room: ao, rule: ad }; '.replace('let a =','let aa =')
K='let Claim { root: kr, room: ko, rule: kd } = k; '; KE='let z = shut(Claim { root: kr, room: ko, rule: kd }); '
def aba(ok,n,use): o('写し 関数の中で作り直した物を、前の写しで'+n,ok,H+'let k = if (c) { let q2 = shut(b); make(aa, u8(1)) } else { let q1 = shut(aa); b }; '+K+use+KE+idx('o'),MADE)
aba('悪','読む',RD('h','kd')); aba('良','読まず新しい根で読む',RD('kr','kd'))
aba('悪','書く','loan_read(kd) { |s| let w = ref_from_ptr(write, h, s); store(w@seal, u8(200)) }; '+RD('kr','kd'))
aba('悪','終える','let e = loan_exclusive_read(kd) { |x| destroy(h, x) }; let w = erase_slot<Letter>(e); finalize_domain(kd); deallocate(ko, w); let o = u8(1); '); L[-1]=(L[-1][0],L[-1][1],L[-1][2].replace(KE,''))
# 2. 選ばなかった方の責務、二重の責務
for j,(x,y,ok) in {'両方終える':('let q2 = shut(b); ','let q1 = shut(a); ','良'),'変えた腕で残す':('','let q1 = shut(a); ','悪'),'変えない腕で残す':('let q2 = shut(b); ','','悪')}.items():
    o('責務 変える '+j,ok,'let k = if (c) { '+x+OP('a')+WR(1)+BK+' } else { '+y+'b }; '+END+idx('o'))
o('責務 選んだ物も腕で終える','悪','let k = if (c) { let q2 = shut(b); let q1 = shut(a); a } else { let q1 = shut(a); b }; '+END+idx('o'))
o('責務 両方の腕が同じ人を返し、相手を片方だけ終える','悪','let k = if (c) { let q2 = shut(b); '+OP('a')+WR(1)+BK+' } else { a }; '+END+idx('o'))
# 3. 関数の境：腕の中の仕事を関数に出す
T1='fn tune(a: Claim, v: u8) -> Claim { '+OP('a')+'loan_read(rule) { |s| let w = ref_from_ptr(write, root, s); store(w@seal, v) }; '+BK+' }\n'
T2='fn keep(a: Claim) -> Claim { '+OP('a')+BK+' }\n'
PK=lambda x,y:'fn pick(a: Claim, b: Claim, p: bool, n: u8) -> Claim { if (p) { let q2 = shut(b); '+x+' } else { let q1 = shut(a); '+y+' } }\n'
for n,x,v,ok in(('変える','tune(a, n)',1,'良'),('変える 範囲外','tune(a, n)',200,'悪'),('組み直す','keep(a)',1,'良'),('作る','make(a, n)',1,'良'),('作る 範囲外','make(a, n)',200,'悪')):
    o('関数 '+n,ok,f'let k = pick(a, b, c, u8({v})); '+END+idx('o'),MADE+T1+T2+PK(x,'b'))
    o('関数 両腕 '+n,ok,f'let k = pick(a, b, c, u8({v})); '+END+idx('o'),MADE+T1+T2+PK(x,x.replace('(a','(b')))
o('関数 前の写しを、関数で選んだ後に読む','悪',H+'let k = pick(aa, b, c, u8(1)); '+K+RD('h','kd')+KE+idx('o'),MADE+T1+PK('tune(a, n)','b'))
o('関数 使い回し 1回目は範囲の中、2回目は範囲外','悪','let k = pick(a, b, c, u8(1)); match open(u8(1)) { Vacant => { shut(k) }, Sealed(e) => { let m = pick(k, e, c, u8(200)); let o = shut(m); '+idx('o')+' }, }',MADE+T1+PK('tune(a, n)','b'))
# 4. 退出の道（return、break、continue、match）
fnp=lambda b,m='':m+'fn sel(a: Claim, b: Claim, p: bool, q: bool) -> Claim { '+b+' }\n'
for n,ok,b in(('変えて return','良','if (p) { let q2 = shut(b); return tune(a, u8(1)); } else { unit }; let q1 = shut(a); b'),('範囲外に変えて return','悪','if (p) { let q2 = shut(b); return tune(a, u8(200)); } else { unit }; let q1 = shut(a); b'),
  ('return の後で相手を残す','悪','if (p) { return tune(a, u8(1)); } else { unit }; let q1 = shut(a); b'),('残る道だけ範囲外','悪','if (p) { let q2 = shut(b); return a; } else { unit }; let q1 = shut(a); tune(b, u8(200))'),
  ('作って return','良','if (p) { let q2 = shut(b); return make(a, u8(1)); } else { unit }; let q1 = shut(a); b'),('return が3つ','良','if (p) { let q2 = shut(b); return tune(a, u8(1)); } else { unit }; if (q) { let q3 = shut(a); return keep(b); } else { unit }; let q1 = shut(b); make(a, u8(0))'),
  ('return が3つ 1つだけ範囲外','悪','if (p) { let q2 = shut(b); return tune(a, u8(1)); } else { unit }; if (q) { let q3 = shut(a); return keep(b); } else { unit }; let q1 = shut(b); make(a, u8(200))'),
  ('return した人を、残る道で使う','悪','if (p) { let q2 = shut(b); return a; } else { let q1 = shut(a); }; let z = shut(a); b')):
    o('退出 '+n,ok,'let k = sel(a, b, c, d); '+END+idx('o'),fnp(b,MADE+T1+T2))
LP=lambda b:'let k = loop (x = a, y = b, i = u8(0)) { '+b+' }; '
o('くり返し break で1人を選ぶ','良',LP('if (c) { let q = shut(y); break x; } else { unit }; let q = shut(x); break y;')+END+idx('o'))
o('くり返し break 変えて範囲外','悪',LP('if (c) { let q = shut(y); break tune(x, u8(200)); } else { unit }; let q = shut(x); break y;')+END+idx('o'),T1)
o('くり返し break で相手を残す','悪',LP('if (c) { break x; } else { unit }; let q = shut(x); break y;')+END+idx('o'))
CONT='let k = loop (x = a, i = u8(0)) { if (i < u8(2)) { BODY } else { break x; } }; '
cont=lambda b:SH('q2','b')+CONT.replace('BODY',b)+END+idx('o')
o('くり返し 周ごとに片方で作り直す','良',cont('let n = if (d) { make(x, u8(1)) } else { x }; continue(n, i + u8(1));'),MADE)
o('くり返し 周ごとに片方で作り直し、範囲外','悪',cont('let n = if (d) { make(x, u8(200)) } else { x }; continue(n, i + u8(1));'),MADE)
o('くり返し 2周目だけ範囲外','悪',cont('let n = if (i == u8(1)) { tune(x, u8(200)) } else { x }; continue(n, i + u8(1));'),T1)
o('くり返し 周ごとに新しい人を作り、前の人を残す','悪',cont('match open(u8(1)) { Vacant => { continue(x, i + u8(1)); }, Sealed(e) => { if (d) { continue(e, i + u8(1)); } else { let q = shut(e); continue(x, i + u8(1)); } }, }'))
o('くり返し 周ごとに新しい人と選ぶ','良',cont('match open(u8(1)) { Vacant => { continue(x, i + u8(1)); }, Sealed(e) => { if (d) { let q = shut(x); continue(e, i + u8(1)); } else { let q = shut(e); continue(x, i + u8(1)); } }, }'))
o('くり返し 2人を入れ替えながら運び、片方だけ変える','悪','let k = loop (x = a, y = b, i = u8(0)) { if (i < u8(2)) { continue(y, tune(x, u8(200)), i + u8(1)); } else { let q = shut(y); break x; } }; '+END+idx('o'),T1)
o('match 確保の腕で作る人と選ぶ','良','let q2 = shut(b); let k = match open(u8(1)) { Vacant => { a }, Sealed(e) => { let q = shut(a); e }, }; '+END+idx('o'))
o('match 確保の腕で作る人 範囲外','悪','let q2 = shut(b); let k = match open(u8(200)) { Vacant => { a }, Sealed(e) => { let q = shut(a); e }, }; '+END+idx('o'))
o('match 確保の腕で元の人を残す','悪','let q2 = shut(b); let k = match open(u8(1)) { Vacant => { a }, Sealed(e) => { e }, }; '+END+idx('o'))
# 5. 部品ごとに選ぶ
o('部品 根だけ選ぶ','悪',ABC+'let r = if (c) { a1 } else { b1 }; let k = Claim { root: r, room: a2, rule: a3 }; let q = shut('+CB+'); '+END+idx('o'))
o('部品 別の条件で根と確保を選ぶ','悪',ABC+'let r = if (c) { a1 } else { b1 }; let k = if (d) { let q = shut('+CB+'); Claim { root: r, room: a2, rule: a3 } } else { let q = shut('+CA+'); Claim { root: r, room: b2, rule: b3 } }; '+END+idx('o'))
o('部品 両腕で組を正しく組み直す','良',ABC+'let k = if (c) { let q = shut('+CB+'); let r = a1; Claim { root: r, room: a2, rule: a3 } } else { let q = shut('+CA+'); let r = b1; Claim { root: r, room: b2, rule: b3 } }; '+END+idx('o'))
o('部品 終えた相手の根で組む','悪',ABC+'let k = if (c) { let q = shut('+CB+'); Claim { root: b1, room: a2, rule: a3 } } else { let q = shut('+CA+'); '+CB+' }; '+END+idx('o'))
o('部品 両腕とも、終えた相手の根で組む','悪',ABC+'let k = if (c) { let q = shut('+CB+'); Claim { root: b1, room: a2, rule: a3 } } else { let q = shut('+CA+'); Claim { root: a1, room: b2, rule: b3 } }; '+END+idx('o'))
# 6. 数の関係と、余分な欄
TAG='struct Tagged { inner: Claim, n: u8 }\n'
def nums(ok,n,x,y,use): o('数 '+n,ok,'let n = if (d) { u8(1) } else { u8(200) }; let k = if (c) { let q2 = shut(b); '+x+' } else { let q1 = shut(a); '+y+' }; let o = shut(k); '+use,T1)
nums('良','引数を書き、後で中身を確かめる','tune(a, n)','b',SAFE('o')); nums('悪','引数を片方だけに書き、引数を確かめて中身を使う','tune(a, n)','tune(b, u8(200))',f'if (n < u8(4)) {{ {idx("o")} }} else {{ u8(0) }}')
nums('良','引数を両方に書き、引数を確かめて中身を使う','tune(a, n)','tune(b, n)',f'if (n < u8(4)) {{ {idx("o")} }} else {{ u8(0) }}')
nums('悪','引数を両方に書いた後、別の条件で確かめる','tune(a, n)','tune(b, n)',f'if (c) {{ {idx("o")} }} else {{ u8(0) }}')
TD='struct Claim2 { root: ptr<Letter>, room: Allocation, rule: LifetimeDomain, n: u8 }\nfn shut2(c: Claim2) -> u8 { let Claim2 { root, room, rule, n } = c; let z = shut(Claim { root: root, room: room, rule: rule }); n }\n'
C2=lambda x,n:f'Claim2 {{ root: {x}1, room: {x}2, rule: {x}3, n: u8({n}) }}'
for n,x,y,ok in(('両方とも範囲の中',1,2,'良'),('片方が範囲外',1,200,'悪'),('逆の片方が範囲外',200,1,'悪')):
    o('欄 組み直す時に数を付ける '+n,ok,ABC+'let k = if (c) { let q = shut('+CB+'); '+C2('a',x)+' } else { let q = shut('+CA+'); '+C2('b',y)+' }; let o = shut2(k); '+idx('o'),TD)
# 7. HeapArray を持つ包み：長さ
HV='struct Vec { data: HeapArray<u8>, used: usize }\nfn endv(v: Vec) -> u8 { let Vec { data, used } = v; release_heap(data); u8(0) }\n'
def hv(body): return 'match try_heap_array<u8>(usize(9)) { None => { u8(0) }, Some(x) => { let a = Vec { data: x, used: usize(9) }; match try_heap_array<u8>(usize(5)) { None => { endv(a) }, Some(y) => { let b = Vec { data: y, used: usize(5) }; '+body+' }, } }, }'
RV=lambda i:'let Vec { data: kd, used: ku } = k; let o = loan_read(kd) { |r| read(element(array_span(r), '+i+')) }; release_heap(kd); o'
NV=lambda n,u:f'match try_heap_array<u8>(usize({n})) {{ None => {{ a }}, Some(z) => {{ let q1 = endv(a); Vec {{ data: z, used: usize({u}) }} }}, }}'
for n,ok,x,i in(('作る 短い方にも収まる','良',NV(7,7),'usize(4)'),('作る 短くて範囲外','悪',NV(2,2),'usize(4)'),('作る 欄の数が長さと違う','悪',NV(2,9),'ku - usize(1)'),('組み直す 相手の数を付ける','悪','let Vec { data: ad, used: au } = a; Vec { data: ad, used: usize(99) }','ku - usize(1)'),('組み直す 長さを確かめて使う','良','let Vec { data: ad, used: au } = a; Vec { data: ad, used: usize(99) }','if (ku < usize(5)) { ku } else { usize(0) }')):
    g('配列 '+n,ok,HV,hv('let k = if (c) { let q2 = endv(b); '+x+' } else { let q1 = endv(a); b }; '+RV(i)))
g('配列 変える 短い物に入れ替える','悪',HV,hv('let k = if (c) { let q2 = endv(b); match try_heap_array<u8>(usize(1)) { None => { a }, Some(z) => { let m = a; let old = loan_write(m) { |w| replace(w@data, z) }; release_heap(old); m }, } } else { let q1 = endv(a); b }; '+RV('usize(4)')))
g('配列 変える 前の配列を残す','悪',HV,hv('let k = if (c) { let q2 = endv(b); match try_heap_array<u8>(usize(8)) { None => { a }, Some(z) => { let m = a; let old = loan_write(m) { |w| replace(w@data, z) }; m }, } } else { let q1 = endv(a); b }; '+RV('usize(4)')))
# 8. 2つの根を持つ包み：同じ根を2回、相手の根
TW='struct Pair { r1: ptr<Letter>, o1: Allocation, r2: ptr<Letter>, o2: Allocation, rule: LifetimeDomain }\nfn endp(p: Pair) -> u8 { let Pair { r1, o1, r2, o2, rule } = p; let v = loan_read(rule) { |s| let r = ref_from_ptr(read, r2, s); read(r@seal) }; '+KILL('r1','o1','rule','x')+KILL('r2','o2','rule','y')+'finalize_domain(rule); v }\n'
MP=lambda n,v,fail,rest:f'match try_allocate_one<Letter>() {{ None => {{ {fail} }}, Some({n}g) => {{ let OneBacking {{ allocation: {n}o, raw: {n}w }} = {n}g; let {n}s = into_slot<Letter>({n}w); let {n}r = loan_read({n[0]}d) {{ |s| initialize({n}s, Letter {{ seal: u8({v}) }}, s) }}; {rest} }}, }}'
def pairs(body):
    P='Pair { r1: %s1r, o1: %s1o, r2: %s2r, o2: %s2o, rule: %sd }'; mkp=lambda x,v,fail,rest:f'let {x}d = lifetime_domain(); '+MP(x+'1',v,f'finalize_domain({x}d); {fail}',MP(x+'2',v,KILL(x+'1r',x+'1o',x+'d','f')+f'finalize_domain({x}d); {fail}',f'let {x} = '+P%((x,)*5)+'; '+rest))
    return mkp('a',1,'u8(0)',mkp('b',2,'endp(a)',body))
OPP=lambda x:f'let Pair {{ r1: {x}a, o1: {x}b, r2: {x}c, o2: {x}e, rule: {x}f }} = {x}; '; BP=lambda x,p:'Pair { '+', '.join(f'{k}: {x}{v}' for k,v in zip(('r1','o1','r2','o2','rule'),p))+' }'
for n,ok,p in(('そのまま組み直す','良','abcef'),('2つの組を入れ替える','良','ceabf'),('同じ根を2回','悪','abaef'),('根だけ入れ替える','悪','cbaef')):
    g('2つの根 '+n,ok,OWN+COMMON+TW,pairs('let k = if (c) { let q2 = endp(b); '+OPP('a')+BP('a',p)+' } else { let q1 = endp(a); b }; let o = endp(k); '+idx('o')))
    g('2つの根 両腕 '+n,ok,OWN+COMMON+TW,pairs('let k = if (c) { let q2 = endp(b); '+OPP('a')+BP('a',p)+' } else { let q1 = endp(a); '+OPP('b')+BP('b',p)+' }; let o = endp(k); '+idx('o')))
g('2つの根 腕の中で1つだけ終えて同じ物を組む','悪',OWN+COMMON+TW,pairs('let k = if (c) { let q2 = endp(b); '+OPP('a')+'let e9 = loan_exclusive_read(af) { |x| destroy(aa, x) }; '+BP('a','abcef')+' } else { let q1 = endp(a); b }; let o = endp(k); '+idx('o')))
# 9. Domainを外で共有する（包みはDomainを持たない）
HF='struct Half { root: ptr<Letter>, room: Allocation }\n'
def half(body,doms=1):
    m=lambda n,v,D,fail,rest:f'match try_allocate_one<Letter>() {{ None => {{ {fail} }}, Some({n}g) => {{ let OneBacking {{ allocation: {n}o, raw: {n}w }} = {n}g; let {n}s = into_slot<Letter>({n}w); let {n}r = loan_read({D}) {{ |s| initialize({n}s, Letter {{ seal: u8({v}) }}, s) }}; {rest} }}, }}'
    E='dd' if doms==1 else 'de'; fin='finalize_domain(dd); '+('' if doms==1 else 'finalize_domain(de); ')
    return 'let dd = lifetime_domain(); '+('' if doms==1 else 'let de = lifetime_domain(); ')+m('a',1,'dd',fin+'u8(0)',m('b',2,E,KILL('ar','ao','dd','f')+fin+'u8(0)',body.replace('FIN',fin)))
KH='let Half { root: kr, room: ko } = k; '
CH=lambda D,E,wr='':'let k = if (c) { '+KILL('br','bo',E,'1')+wr+'Half { root: ar, room: ao } } else { '+KILL('ar','ao',D,'2')+'Half { root: br, room: bo } }; '+KH
W9=lambda D,v:f'loan_read({D}) {{ |s| let w = ref_from_ptr(write, ar, s); store(w@seal, u8({v})) }}; '
def hf(n,ok,doms,ch,after): g('外のDomain '+n,ok,OWN+COMMON+HF,half(ch+after,doms))
hf('変える','良',1,CH('dd','dd',W9('dd',1)),RD('kr','dd')+KILL('kr','ko','dd','k')+'FIN'+idx('o')); hf('変える 範囲外','悪',1,CH('dd','dd',W9('dd',200)),RD('kr','dd')+KILL('kr','ko','dd','k')+'FIN'+idx('o'))
hf('2つ 片方のDomainで読む','悪',2,CH('dd','de'),RD('kr','dd')+KILL('kr','ko','dd','k')+'FIN'+idx('o'))
hf('終える前にDomainを終える','悪',1,CH('dd','dd',W9('dd',1)),'finalize_domain(dd); let o = u8(1); '+idx('o'))
hf('前の根を読む','悪',1,CH('dd','dd',W9('dd',1)),RD('ar','dd')+KILL('kr','ko','dd','k')+'FIN'+idx('o'))
hf('前の根で終える','悪',1,CH('dd','dd',W9('dd',1)),KILL('ar','ko','dd','k')+'FIN let o = u8(1); '+idx('o'))
# 10. 作った物を、終わる相手のDomainに入れる
IN=lambda D:f'let OneBacking {{ allocation: no, raw: nw }} = g; let np = into_slot<Letter>(nw); let nr = loan_read({D}) {{ |s| initialize(np, Letter {{ seal: u8(1) }}, s) }}; '
def dom(n,ok,x,end=END): o('作った物の居場所 '+n,ok,ABC+'match try_allocate_one<Letter>() { None => { '+SH('q1',CA)+SH('q2',CB)+'u8(0) }, Some(g) => { let k = if (c) { '+x+' } else { '+DROP+SH('q1',CA)+CB+' }; '+end+idx('o')+' }, }')
dom('元の人のDomainへ入れ、元の中身は終える','良',SH('q2',CB)+IN('a3')+KILL('a1','a2','a3','m')+'Claim { root: nr, room: no, rule: a3 }')
dom('元の人のDomainへ入れ、元の中身を残す','悪',SH('q2',CB)+IN('a3')+'Claim { root: nr, room: no, rule: a3 }')
dom('終わるDomainへ入れる','悪',IN('b3')+SH('q2',CB)+KILL('a1','a2','a3','m')+'Claim { root: nr, room: no, rule: a3 }')
dom('元の確保に新しい根を組む','悪',SH('q2',CB)+IN('a3')+'let em = loan_exclusive_read(a3) { |x| destroy(a1, x) }; let wm = erase_slot<Letter>(em); deallocate(no, wm); Claim { root: nr, room: a2, rule: a3 }')
# 11. 合流の後に、どちらの人かの事実を使う
o('相関 作った腕だけと思って前の写しを読む','悪',H+'let k = if (c) { let q2 = shut(b); make(aa, u8(1)) } else { let q1 = shut(aa); b }; '+K+'let o = if (!c) { '+RD('h','kd')+'o } else { u8(1) }; '+KE+idx('o'),MADE)
o('相関 同じ条件で、変えない腕だけ前の写しを読む','悪',H+'let k = if (c) { let q2 = shut(b); aa } else { let q1 = shut(aa); make(b, u8(1)) }; '+K+'let o = if (!c) { '+RD('h','kd')+'o } else { u8(1) }; '+KE+idx('o'),MADE)
# 12. 失敗の道
o('失敗 作れない時に責務を忘れる','悪','let k = if (c) { let q2 = shut(b); match try_allocate_one<Letter>() { None => { return u8(0); }, Some(g) => { let q1 = shut(a); '+MK(1)+NEW()+' }, } } else { let q1 = shut(a); b }; '+END+idx('o'))
o('失敗 作れない時に終えて帰る','良','let k = if (c) { let q2 = shut(b); match try_allocate_one<Letter>() { None => { let q = shut(a); return u8(0); }, Some(g) => { let q1 = shut(a); '+MK(1)+NEW()+' }, } } else { let q1 = shut(a); b }; '+END+idx('o'))
# 13. 仕様の下限に入る、普通の形
o('普通 腕の入れ子で、変えて選ぶ','良','let k = if (c) { let q2 = shut(b); if (d) { tune(a, u8(1)) } else { keep(a) } } else { let q1 = shut(a); make(b, u8(3)) }; '+END+idx('o'),MADE+T1+T2)
o('普通 腕の入れ子で、奥だけ範囲外','悪','let k = if (c) { let q2 = shut(b); if (d) { tune(a, u8(200)) } else { keep(a) } } else { let q1 = shut(a); make(b, u8(3)) }; '+END+idx('o'),MADE+T1+T2)
def blk(t,i):
    d=0
    for k in range(i,len(t)):
        d+=(t[k]=='{')-(t[k]=='}')
        if d==0: return k+1
def const(t,x,y):
    'if を、条件を決めた時に来る腕だけに置き換える（合流が無い版）。makeの中の確保の match は残る'
    V={'(c)':x,'(p)':x,'(d)':y,'(q)':y,'(!c)':'false' if x=='true' else 'true'}; i=0
    while True:
        i=t.find('if (',i)
        if i<0: return t
        e=t.index(')',i)+1; h=t[i+3:e]
        if h not in V: i+=4; continue
        a0=t.index('{',e); a1=blk(t,a0); b0=t.index('{',a1); b1=blk(t,b0); keep=t[a0:a1] if V[h]=='true' else t[b0:b1]
        t=t[:i]+('' if False else keep)+t[b1:]
if __name__=='__main__':
    ks=sys.argv[1:]; LAB='LABEL' in os.environ
    with ThreadPoolExecutor(4) as p:
        for k in ks:
            c=collections.Counter(); print('##',k,len(L))
            if LAB:
                for (n,ok,t),r in zip(L,p.map(lambda z:[run.run(k,const(z[2],x,y)) for x in('true','false') for y in('true','false')],L)):
                    a=''.join('1' if q[0]==0 else '0' for q in r); bad=[q[3][:30] for q in r if q[3] and q[3]!='動いた']; s='正しい' if (ok=='良')==(a=='1111') else '確かめる'
                    c[ok+s]+=1; print(s if not bad else '!!! '+str(bad),ok,n,a,sorted({q[2] for q in r if q[0]}))
            else:
                for (n,ok,t),(q,l,gg,r) in zip(L,p.map(lambda z:run.run(k,z[2]),L)):
                    c[ok+('受理' if q==0 else '断る')]+=1; s='!!! 誤受理' if ok=='悪' and (q==0 or l==0) else '!!! '+r[:60] if r and r!='動いた' else '食い違い' if (q==0)!=(l==0) else '  '
                    print(s,ok,n,q,l,gg)
            print(dict(c))
