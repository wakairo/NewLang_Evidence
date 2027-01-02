"""設計 OWNER_WORDS.md（#2596 issuecomment-8302790499）の欄の一覧に無い所の、悪い例と対の良い例。own36.py の続き。
usage: ownhole36.py 基準 [本体なし…]    ownhole36.py show 番号"""
import sys,own36
from own36 import *
L=[]; M='fn main() -> unit { unit }\n'; BIG='struct Big { a: u8, b: u8, c: u8, e: u8, f: u8, g: u8, h: u8, i: u8 }\n'
def add(ax,nm,ok,src): L.append((ax,nm,'',bool(ok),src+M))
t=T(1); U=t.un('a','a')+t.un('b','b'); da=t.die('a'); db=t.die('b')
# I 持ち主でない ptr が結果に混ざる。それがどの根か、生きているか
t2=T(1); D2=t.D+'struct Res { r: ptr<N>, a: Allocation, n: u8, d: LifetimeDomain, p: ptr<N> }\n'
RES=lambda o,p:'Res {'+o[5:-2]+f', p: {p} }}'; A=t.mk('ar','aa','an','ad'); B=t.mk('br','ba','bn','bd')
re_='let ae = loan_exclusive_read(ad) { |x| destroy(ar, x) }; let n0 = loan_read(ad) { |s| initialize(ae, N { k: u8(1), next: '+NO+' }, s) }; '
I={'同じ根':(U+db+RES(A,'ar'),'same'),'終えた b':(U+db+RES(A,'br'),'dead'),'作り直す前の根':(U+db+re_+RES(t.mk('n0','aa','an','ad'),'ar'),'dead'),'作り直した後の根':(U+db+re_+RES(t.mk('n0','aa','an','ad'),'n0'),'same'),
 '両方とも選ぶ（そろえて）':(U+f'if (c) {{ {db}{RES(A,"ar")} }} else {{ {da}{RES(B,"br")} }}','same'),
 '両方とも選ぶ（片方は食い違い）':(U+f'if (c) {{ {db}{RES(A,"br")} }} else {{ {da}{RES(B,"br")} }}','dead')}
K='let Res { r: kr, a: ka, n: kn, d: kd, p: kp } = k0; '; E=t.end('k')
rd=lambda p:f'loan_read(kd) {{ |s| let q = ref_from_ptr(read, {p}, s); read(q@k) }}'
wr=lambda p,v:f'loan_read(kd) {{ |s| let q = ref_from_ptr(write, {p}, s); store(q@k, u8({v})) }}; '
for fn,(b,i) in I.items():
    f=TN+D2+f'fn f(a: Own, b: Own, c: bool) -> Res {{ {b} }}\n'; f2=f+'fn m(a: Own, b: Own, c: bool) -> Res { f(a, b, c) }\n'
    for via in(0,1):
        for pr,(ok,post) in {'使わない':(1,E+'u8(1)'),'p で読む':(i=='same',f'let v = {rd("kp")}; '+E+'v'),'p で 250 を書き、持ち主の ptr で読んで番号に使う':(0,wr('kr',3)+wr('kp',250)+f'let v = {rd("kr")}; '+E+AT('v')),
          '持ち主の ptr で 250 を書き、p で読んで番号に使う':(0,wr('kp',3)+wr('kr',250)+f'let v = {rd("kp")}; '+E+AT('v')),'p で 3 を書き、持ち主の ptr で読んで番号に使う':(i=='same',wr('kr',3)+wr('kp',3)+f'let v = {rd("kr")}; '+E+AT('v')),
          '持ち主を終えた後に p で読む':(0,(E[:E.index('finalize')]+f'let v = {rd("kp")}; finalize_domain(kd); v')),'p で終える':(i=='same',E.replace('destroy(kr','destroy(kp')+'u8(1)')}.items():
            add('I 持ち主でない ptr が結果に混ざる',fn+'・'+pr+('・間の関数' if via else ''),ok,(f2 if via else f)+go(open2(t,f'let k0 = {"m" if via else "f"}(a, b, c); '+K+post)))
# J 結果の ptr が、持ち主の根か、借りているだけの根か
w0=T(0)
def outer(body): return open2(w0,w0.un('a','x')+w0.un('b','y')+body)   # d1 の下に xr,xa と yr,ya
ex=lambda p:f'let {p}e = loan_exclusive_read(d1) {{ |x| destroy({p}r, x) }}; deallocate({p}a, erase_slot<N>({p}e)); '
fin=ex('x')+ex('y')+'finalize_domain(d1); '
r1=lambda p:f'loan_read(d1) {{ |s| let q = ref_from_ptr(read, {p}, s); read(q@k) }}'
w1=lambda p,v:f'loan_read(d1) {{ |s| let q = ref_from_ptr(write, {p}, s); store(q@k, u8({v})) }}; '
for fn,b in(('選ぶ','if (c) { p } else { q }'),('p','p')):
    f=TN+w0.D+f'fn f(p: ptr<N>, q: ptr<N>, c: bool) -> ptr<N> {{ {b} }}\n'; cl='let z = f(xr, yr, c); '
    for pr,ok,post in(('読む',1,f'let v = {r1("z")}; '+fin+'v'),('前の p も読む',1,f'let v = {r1("z")}; let v2 = {r1("xr")}; '+fin+'v'),('結果で 250、前の p で番号',0,w1('xr',3)+w1('z',250)+f'let v = {r1("xr")}; '+fin+AT('v')),('前の p で 250、結果で番号',0,w1('xr',3)+w1('yr',3)+w1('xr',250)+f'let v = {r1("z")}; '+fin+AT('v')),
      ('p の持ち主を終えてから、結果で読む',0,ex('x')+f'let v = {r1("z")}; '+ex('y')+'finalize_domain(d1); v'),('q の持ち主を終えてから、結果で読む',fn=='p',ex('y')+f'let v = {r1("z")}; '+ex('x')+'finalize_domain(d1); v')):
        add('J 借りた ptr を選んで返す',fn+'・'+pr,ok,f+go(outer(cl+post)))
# H 責務でない根を終える：ptr だけを受け取り、場所（Slot / Storage）を返す。link の先を終える
EXD='z: '+EX
ST={'終えて Storage を返す':(f'fn f(p: ptr<N>, {EXD}) -> Storage {{ let e = destroy(p, z); erase_slot<N>(e) }}\n','let xs = loan_exclusive_read(d1) { |z| f(xr, z) }; deallocate(xa, xs); ')}
LK=lambda p,q:f'loan_read(d1) {{ |s| let w = ref_from_ptr(write, {p}, s); store(w@next, {OP}::Some({q})) }}; '
for fn,(f,cl) in ST.items():
    g=TN+w0.D+f; rest=ex('y')+'finalize_domain(d1); '
    for pr,ok,body in(('終える',1,cl+rest+'u8(1)'),('前の ptr で読む',0,cl+f'let v = {r1("xr")}; '+rest+'v'),('別の根を読む',1,cl+f'let v = {r1("yr")}; '+rest+'v'),('別の根の確保で返す',0,cl.replace('deallocate(xa','deallocate(ya')+'let ye = loan_exclusive_read(d1) { |x| destroy(yr, x) }; deallocate(xa, erase_slot<N>(ye)); finalize_domain(d1); u8(1)'),
       ('link から、終えた根を読む',0,LK('yr','xr')+cl+f'let v = loan_read(d1) {{ |s| let q = ref_from_ptr(read, yr, s); match read(q@next) {{ None => {{ u8(0) }}, Some(h) => {{ let q2 = ref_from_ptr(read, h, s); read(q2@k) }}, }} }}; '+rest+'v'),('終え忘れたまま Domain を閉じる',0,cl+'finalize_domain(d1); u8(1)')):
        add('H 責務でない根を終える',fn+'・'+pr,ok,g+go(outer(body)))
# link の先の根を終え、場所を返す。呼ぶ側は a だけを渡し、b の確保は手元にある
SLK=f'fn f(p: ptr<N>, g: Storage, {EXD}, d: ref<read,LifetimeDomain>) -> Storage {{ g }}\n'
SL2=('fn f(p: ptr<N>, d: LifetimeDomain) -> Kit2 { let nx = loan_read(d) { |s| let q = ref_from_ptr(read, p, s); read(q@next) }; match nx { None => { Kit2::None2(d) }, Some(h) => { let e = loan_exclusive_read(d) { |x| destroy(h, x) }; Kit2::Some2(Ds { d: d, w: erase_slot<N>(e) }) }, } }\n','struct Ds { d: LifetimeDomain, w: Storage }\nsum Kit2 { None2(LifetimeDomain), Some2(Ds), }\n')
# 根だけを終え、確保と Domain は返す／持ち主のうち ptr を渡さず、確保だけを通す
for fn,f,cl in (('Domain を受け取り、根を終え、両方返す','struct Ds { d: LifetimeDomain, w: Storage }\nfn f(p: ptr<N>, d: LifetimeDomain) -> Ds { let e = loan_exclusive_read(d) { |x| destroy(p, x) }; let w = erase_slot<N>(e); Ds { d: d, w: w } }\n','let Ds { d: d3, w: xs } = f(xr, d1); deallocate(xa, xs); '),
                ('Domain を受け取り、link の先を終える','struct Ds { d: LifetimeDomain, w: Storage }\nfn f(p: ptr<N>, h: ptr<N>, d: LifetimeDomain) -> Ds { let e = loan_exclusive_read(d) { |x| destroy(h, x) }; let w = erase_slot<N>(e); Ds { d: d, w: w } }\n','let Ds { d: d3, w: xs } = f(yr, xr, d1); deallocate(xa, xs); ')):
    d3=lambda x:x.replace('d1','d3'); rest=d3(ex('y'))+'finalize_domain(d3); '
    for pr,ok,body in(('終える',1,cl+rest+'u8(1)'),('前の ptr で読む',0,cl+f'let v = {d3(r1("xr"))}; '+rest+'v'),('別の根を読む',1,cl+f'let v = {d3(r1("yr"))}; '+rest+'v'),('Domain を閉じる（別の根が残る）',0,cl+'finalize_domain(d3); u8(1)'),
       ('link から、終えた根を読む',0,LK('yr','xr')+cl+f'let v = loan_read(d3) {{ |s| let q = ref_from_ptr(read, yr, s); match read(q@next) {{ None => {{ u8(0) }}, Some(h) => {{ let q2 = ref_from_ptr(read, h, s); read(q2@k) }}, }} }}; '+rest+'v')):
        add('H 責務でない根を終える',fn+'・'+pr,ok,TN+w0.D+f+go(outer(body)))
# G 確保の大きさと並び。Storage と Allocation の組を返す
KIT='struct Kit { m: Allocation, w: Storage }\nsum KC { Non, Got(Kit), }\n'
new=lambda ty:f'match try_allocate_one<{ty}>() {{ None => {{ KC::Non }}, Some(g) => {{ let OneBacking {{ allocation: m, raw: w }} = g; KC::Got(Kit {{ m: m, w: w }}) }}, }}'
def put(ty,init,k='k'): return f'let Kit {{ m: m, w: w }} = {k}; let d = lifetime_domain(); let i = into_slot<{ty}>(w); let r = loan_read(d) {{ |s| initialize(i, {init}, s) }}; let e = loan_exclusive_read(d) {{ |x| destroy(r, x) }}; finalize_domain(d); deallocate(m, erase_slot<{ty}>(e)); u8(1)'
BI='Big { a: u8(1), b: u8(1), c: u8(1), e: u8(1), f: u8(1), g: u8(1), h: u8(1), i: u8(1) }'; S1='struct Sm { a: u8 }\n'; SI='Sm { a: u8(1) }'
for fn,b,i in(('大きい場所',new('Big'),'B'),('小さい場所',new('Sm'),'S')):
    f=BIG+S1+KIT+f'fn f(c: bool) -> KC {{ {b} }}\n'
    for ty,ini in(('Big',BI),('Sm',SI)): add('G 返した場所の大きさ（新しい確保）',fn+'・'+ty+' を置く',i==ty[0],f+go(f'match f(c) {{ Non => {{ u8(0) }}, Got(k) => {{ {put(ty,ini)} }}, }}'))
fr=lambda k:f'let Kit {{ m: {k}m, w: {k}w }} = {k}; '; dd=lambda k:f'deallocate({k}m, {k}w); '; kt=lambda k:f'Kit {{ m: {k}m, w: {k}w }}'
for fn,b,i in(('大きい方',fr('a')+fr('b')+dd('b')+kt('a'),'B'),('小さい方',fr('a')+fr('b')+dd('a')+kt('b'),'S'),('選ぶ',fr('a')+fr('b')+f'if (c) {{ {dd("b")}{kt("a")} }} else {{ {dd("a")}{kt("b")} }}','?'),('逆に選ぶ',fr('a')+fr('b')+f'if (c) {{ {dd("a")}{kt("b")} }} else {{ {dd("b")}{kt("a")} }}','?'),('確保と場所を食い違える',fr('a')+fr('b')+'deallocate(bm, aw); Kit { m: am, w: bw }','x')):
    f=BIG+S1+KIT+f'fn f(a: Kit, b: Kit, c: bool) -> Kit {{ {b} }}\n'
    for ty,ini in(('Big',BI),('Sm',SI)):
        add('G2 返した場所の大きさ（受け取った確保）',fn+'・'+ty+' を置く',i==ty[0],f+go(f'match try_allocate_one<Big>() {{ None => {{ u8(0) }}, Some(g) => {{ let OneBacking {{ allocation: am, raw: aw }} = g; match try_allocate_one<Sm>() {{ None => {{ deallocate(am, aw); u8(0) }}, Some(h) => {{ let OneBacking {{ allocation: bm, raw: bw }} = h; let k = f(Kit {{ m: am, w: aw }}, Kit {{ m: bm, w: bw }}, c); {put(ty,ini)} }}, }} }}, }}'))
# P 2人を返す。出口で入れ替わる
TW=t.D+'struct Two { xr: ptr<N>, xa: Allocation, xn: u8, xd: LifetimeDomain, yr: ptr<N>, ya: Allocation, yn: u8, yd: LifetimeDomain }\n'
pf=lambda p,o:', '.join(p+m for m in o[6:-2].split(', ')); XY=lambda x,y:f'Two {{ {pf("x",x)}, {pf("y",y)} }}'
for fn,b,i in(('そのまま',U+XY(A,B),'ab'),('入れ替える',U+XY(B,A),'ba'),('条件で入れ替える',U+f'if (c) {{ {XY(A,B)} }} else {{ {XY(B,A)} }}','?'),('確保だけ入れ替える',U+XY(t.mk('ar','ba','an','ad'),t.mk('br','aa','bn','bd')),'x'),('Domain だけ入れ替える',U+XY(t.mk('ar','aa','an','bd'),t.mk('br','ba','bn','ad')),'x')):
    f=TN+TW+f'fn f(a: Own, b: Own, c: bool) -> Two {{ {b} }}\n'; o='let Two { xr: kr, xa: ka, xn: kn, xd: kd, yr: jr, ya: ja, yn: jn, yd: jd } = f(a, b, c); '; EE=E+t.end('j')
    rj=lambda p:rd(p).replace('(kd)','(jd)')
    for pr,ok,post in(('終える',i!='x',EE+'u8(1)'),('x の Domain で前の a を読む',i=='ab',f'let v = {rd("ar0")}; '+EE+'v'),('x の Domain で前の b を読む',i=='ba',f'let v = {rd("br0")}; '+EE+'v'),('y の Domain で前の a を読む',i=='ba',f'let v = {rj("ar0")}; '+EE+'v'),('片方だけ終える',0,E+'u8(1)'),
       ('x に 250 を書き、y の番号',i!='x',wr('kr',250)+f'let v = {rj("jr")}; '+EE+AT('v')),('x に 250 を書き、x の番号',0,wr('kr',250)+f'let v = {rd("kr")}; '+EE+AT('v')),('根を取り違えて終える',0,EE.replace('destroy(kr','destroy(QQ').replace('destroy(jr','destroy(kr').replace('QQ','jr')+'u8(1)')):
        add('P 2人を返す',fn+'・'+pr,ok,f+go(open2(t,o+post)))
if __name__=='__main__': own36.L[:]=L; main()
