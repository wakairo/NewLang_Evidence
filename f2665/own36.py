"""持ち主と LifetimeDomain を受け取る・返す・終える関数の要約（#2596 先行着手の2）の、悪い例の軸。
同じ呼ぶ側に、型が同じで中身だけ違う関数を差し込む。呼ぶ側の判定は、関数の中身で変わる（要約が黙って落とした事実があると、区別できない）。
1列ごとに少なくとも1つ「良」があり、それが通れば、呼ぶ側の書き方は正しい。
usage: own36.py 基準のnewlangc [本体なしのnewlangc…]      own36.py show 番号"""
import sys,subprocess,re,collections
from concurrent.futures import ThreadPoolExecutor
OP='Option<ptr<N>>'; NO=OP+'::None'; EX='exclusive ref<read,LifetimeDomain>'
TN=f'struct N {{ k: u8, next: {OP} }}\n'
AT=lambda o:f'let t = Array<u8,4> {{ u8(1), u8(2), u8(3), u8(4) }}; loan_read(t) {{ |zz| read(element(array_span(zz), usize({o}))) }}'
L=[]
class T:   # own=1：持ち主が自分の Domain を持つ。own=0：Domain は外で共有
    def __init__(s,own): s.o=own; s.D='struct Own { r: ptr<N>, a: Allocation, n: u8'+(', d: LifetimeDomain' if own else '')+' }\nsum Cab { Gone, Here(Own), }\n'
    def mk(s,r,a,n,d): return f'Own {{ r: {r}, a: {a}, n: {n}'+(f', d: {d}' if s.o else '')+' }'
    def un(s,v,p): return f'let Own {{ r: {p}r, a: {p}a, n: {p}n'+(f', d: {p}d' if s.o else '')+f' }} = {v}; '
    def dom(s,p): return p+'d' if s.o else 'd1'
    def lr(s,p,b,z=None): return f'loan_read({s.dom(p)}) {{ |s| {b} }}' if not z or s.o else '{ let s = 0; '+b+' }'
    # 関数の中で p の根を終える。z は終える権利
    def die(s,p): return (f'let {p}e = loan_exclusive_read({p}d) {{ |x| destroy({p}r, x) }}; ' if s.o else f'let {p}e = destroy({p}r, z); ')+f'deallocate({p}a, erase_slot<N>({p}e)); '+(f'finalize_domain({p}d); ' if s.o else '')
    def put(s,p,v): return f'loan_read({p}d) {{ |s| let w = ref_from_ptr(write, {p}r, s); store(w@k, {v}) }}; ' if s.o else f'{{ let w = ref_from_ptr(write, {p}r, s); store(w@k, {v}) }}; '
    # 呼ぶ側で終える
    def end(s,p): return (f'let {p}e = loan_exclusive_read({s.dom(p)}) {{ |x| destroy({p}r, x) }}; deallocate({p}a, erase_slot<N>({p}e)); ')+(f'finalize_domain({p}d); ' if s.o else '')
def funs(t):   # 名前: 本体。a と b を受け取り、1人を返し、もう1人を終える。印：結果の根（a/b/c/新）、中身、権利、番号
    U=t.un('a','a')+t.un('b','b'); A=t.mk('ar','aa','an','ad'); B=t.mk('br','ba','bn','bd'); da=t.die('a'); db=t.die('b')
    F={'a':(U+db+A,dict(root='a')),'b':(U+da+B,dict(root='b')),
       '選ぶ':(U+f'if (c) {{ {db}{A} }} else {{ {da}{B} }}',dict(root='?')),
       'a 番号を替える':(U+db+t.mk('ar','aa','u8(250)','ad'),dict(root='a',n=1)),
       'a 番号は b の物':(U+db+t.mk('ar','aa','bn','ad'),dict(root='a',n=2))}
    if t.o:
        ro='let ro = loan_read(ad) { |s| let q = ref_from_ptr(read, ar, s); ptr_from_ref(q) }; '
        mk=lambda d:f'let n0 = loan_read({d}) {{ |s| initialize(ae, N {{ k: u8(1), next: {NO} }}, s) }}; '
        ae='let ae = loan_exclusive_read(ad) { |x| destroy(ar, x) }; '
        F.update({'a 中身を替える':(U+db+t.put('a','u8(250)')+A,dict(root='a',k=1)),
         'a 条件で中身を替える':(U+db+'if (c) { '+t.put('a','u8(250)')+'unit } else { unit }; '+A,dict(root='a',k=1)),
         'a 読むだけの ptr':(U+db+ro+t.mk('ro','aa','an','ad'),dict(root='a',ro=1)),
         'a 条件で読むだけの ptr':(U+db+ro+f'let rr = if (c) {{ ro }} else {{ ar }}; '+t.mk('rr','aa','an','ad'),dict(root='a',ro=1)),
         '作り直す':(U+db+ae+mk('ad')+t.mk('n0','aa','an','ad'),dict(root='new')),
         '条件で作り直す':(U+db+f'if (c) {{ {ae}{mk("ad")}{t.mk("n0","aa","an","ad")} }} else {{ {A} }}',dict(root='?a')),
         'Domain ごと作り直す':(U+db+ae+'finalize_domain(ad); let nd = lifetime_domain(); '+mk('nd')+t.mk('n0','aa','an','nd'),dict(root='new',dom='new')),
         'a 確保だけ b の物':(U+'let ae = loan_exclusive_read(bd) { |x| destroy(br, x) }; '+'finalize_domain(bd); deallocate(aa, erase_slot<N>(ae)); '+t.mk('ar','ba','an','ad'),dict(root='a',cross=1)),
         'a Domain だけ b の物':(U+'let be = loan_exclusive_read(bd) { |x| destroy(br, x) }; deallocate(ba, erase_slot<N>(be)); finalize_domain(ad); '+t.mk('ar','aa','an','bd'),dict(root='a',cross=1))})
    return F
def open2(t,body,rest=''):
    d='' if t.o else 'let d1 = lifetime_domain(); '; fd='' if t.o else 'finalize_domain(d1); '
    def one(p,k,inner,els): return f'match try_allocate_one<N>() {{ None => {{ {els}{fd}u8(0) }}, Some(g{p}) => {{ let OneBacking {{ allocation: {p}a0, raw: {p}w }} = g{p}; let {p}p = into_slot<N>({p}w); '+(f'let {p}d0 = lifetime_domain(); ' if t.o else '')+f'let {p}r0 = loan_read({p+"d0" if t.o else "d1"}) {{ |s| initialize({p}p, N {{ k: u8({k}), next: {NO} }}, s) }}; '+inner+' }, }'
    e0=f'let ae0 = loan_exclusive_read({"ad0" if t.o else "d1"}) {{ |x| destroy(ar0, x) }}; deallocate(aa0, erase_slot<N>(ae0)); '+('finalize_domain(ad0); ' if t.o else '')
    return d+one('a',1,one('b',2,f'let a = {t.mk("ar0","aa0","u8(1)","ad0")}; let b = {t.mk("br0","ba0","u8(2)","bd0")}; '+body,e0),'')
def add(ax,fn,pr,ok,t,src): L.append((ax,('自分のDomain' if t.o else '外のDomain')+'・'+fn,pr,ok,TN+t.D+src+'fn main() -> unit { unit }\n'))
go=lambda b:f'export(c) fn go(c: bool) -> u8 {{ {b} }}\n'
for t in(T(1),T(0)):
    z='' if t.o else f', z: {EX}'; fd='' if t.o else 'finalize_domain(d1); '
    call='let k = f(a, b, c); ' if t.o else 'let k = loan_exclusive_read(d1) { |z| f(a, b, c, z) }; '
    K=t.un('k','k'); E=t.end('k')+fd; kd=t.dom('k')
    rd=lambda p:f'loan_read({kd}) {{ |s| let q = ref_from_ptr(read, {p}, s); read(q@k) }}'
    wr=lambda p,v:f'loan_read({kd}) {{ |s| let q = ref_from_ptr(write, {p}, s); store(q@k, u8({v})) }}; '
    same=lambda i:i.get('root')=='a' and not i.get('cross')
    PR={ # 呼ぶ側: (良の条件, 呼ぶ前, 呼んだ後)
     '終える':(lambda i:1,'',K+E+'u8(1)'),
     '終え忘れる':(lambda i:0,'',K+fd+'u8(1)'),
     '前の a の ptr で読む':(same,'',K+f'let v = {rd("ar0")}; '+E+'v'),
     '前の b の ptr で読む':(lambda i:i.get('root')=='b','',K+f'let v = {rd("br0")}; '+E+'v'),
     '前の a の ptr で読み、番号に使う（1と分かっている）':(lambda i:same(i) and not i.get('k'),'',K+f'let v = {rd("ar0")}; '+E+AT('v')),
     '結果の ptr で読み、番号に使う':(lambda i:not i.get('k'),'',K+f'let v = {rd("kr")}; '+E+AT('v')),
     '結果の ptr で書く':(lambda i:not i.get('ro'),'',K+wr('kr',3)+E+'u8(1)'),
     '結果で 250 を書き、前の a で読んで番号に使う':(lambda i:0,'',K+wr('kr',250)+f'let v = {rd("ar0")}; '+E+AT('v')),
     '結果で 3 を書き、前の a で読んで番号に使う':(lambda i:same(i) and not i.get('ro'),'',K+wr('kr',3)+f'let v = {rd("ar0")}; '+E+AT('v')),
     '前の a で 250 を書き、結果で読んで番号に使う':(lambda i:0,'',K+wr('ar0',250)+f'let v = {rd("kr")}; '+E+AT('v')),
     '結果の番号を使う':(lambda i:i.get('n')!=1,'',K+E+AT('kn')),
     '前の a の ptr と、結果の確保で終える':(same,'',K+E.replace('destroy(kr','destroy(ar0')+'u8(1)'),
     '前の b の ptr と、結果の確保で終える':(lambda i:i.get('root')=='b','',K+E.replace('destroy(kr','destroy(br0')+'u8(1)'),
     '終えた後に前の a の ptr で終える':(lambda i:0,'',K+(t.end('k') if not t.o else E[:E.index('finalize')])+f'let e9 = loan_exclusive_read({kd}) {{ |x| destroy(ar0, x) }}; '+(fd or 'finalize_domain(kd); ')+'u8(1)'),
     'もう1度渡す a':(lambda i:0,'',K+E+t.un('a','y')+'u8(1)'),
     '借りたまま渡す':(lambda i:0,'@','')}
    if not t.o:
        lk=lambda p,q:f'loan_read(d1) {{ |s| let w = ref_from_ptr(write, {p}, s); store(w@next, {OP}::Some({q})) }}; '
        fo=f'let v = loan_read(d1) {{ |s| let q = ref_from_ptr(read, kr, s); match read(q@next) {{ None => {{ u8(0) }}, Some(y) => {{ let q2 = ref_from_ptr(read, y, s); read(q2@k) }}, }} }}; '
        PR['a の link に b を置いておき、結果からたどる']=(lambda i:i.get('root')=='b',lk('ar0','br0'),K+fo+E+'v')
        PR['b の link に a を置いておき、結果からたどる']=(lambda i:i.get('root')=='a',lk('br0','ar0'),K+fo+E+'v')
        PR['a の link に a を置いておき、結果からたどる']=(lambda i:1,lk('ar0','ar0'),K+fo+E+'v')
    for fn,(b,info) in funs(t).items():
        if not t.o: b=b.replace('let w = ref_from_ptr','let w = ref_from_ptr')
        fd_=f'fn f(a: Own, b: Own, c: bool{z}) -> Own {{ {b} }}\n'
        for pr,(ok,pre,post) in PR.items():
            good=bool(ok(info)) and not info.get('cross')
            if pre=='@':
                body=(t.un('a','q')+'let k = loan_read(qd) { |s| let q = ref_from_ptr(read, ar0, s); let k9 = f('+t.mk('qr','qa','qn','qd')+', b, c); let v = read(q@k); k9 }; ' if t.o else 'let k = loan_read(d1) { |s| let q = ref_from_ptr(read, br0, s); let k9 = loan_exclusive_read(d1) { |z| f(a, b, c, z) }; let v = read(q@k); k9 }; ')+K+E+'u8(1)'
            else: body=pre+call+post
            add('1 1人を返す',fn,pr,good,t,fd_+go(open2(t,body)))
            if fn in('a','b','選ぶ','作り直す','a 中身を替える','a 読むだけの ptr') and pre!='@':   # 間の関数が a と b を入れ替えて渡す
                mid=f'fn m(x: Own, y: Own, c: bool{z}) -> Own {{ f(y, x, c'+('' if t.o else ', z')+') }\n'; i2=dict(info,root={'a':'b','b':'a'}.get(info['root'],info['root'])); i2.update({'n':0,'k':info.get('k')})
                if i2['root']=='b' and '前の a' in pr and '番号に使う' in pr or '結果の ptr で読み' in pr: pass
                add('5 間の関数で入れ替えて渡す',fn,pr,bool(ok(i2)),t,fd_+mid+go(open2(t,body.replace(' f(a, b',' m(a, b'))))
    # 2 変種で返す：終えたか、残したか
    A=t.mk('ar','aa','an','ad'); U=t.un('a','a'); da=t.die('a')
    V={'いつも残す':(U+f'Cab::Here({A})','H'),'いつも終える':(U+da+'Cab::Gone','G'),'条件で終える':(U+f'if (c) {{ Cab::Here({A}) }} else {{ {da}Cab::Gone }}','?')}
    if t.o: V['条件で終え、残す時は作り直す']=(U+f'let ae = loan_exclusive_read(ad) {{ |x| destroy(ar, x) }}; if (c) {{ let n0 = loan_read(ad) {{ |s| initialize(ae, N {{ k: u8(1), next: {NO} }}, s) }}; Cab::Here({t.mk("n0","aa","an","ad")}) }} else {{ deallocate(aa, erase_slot<N>(ae)); finalize_domain(ad); Cab::Gone }}','N')
    vc='let m = f(a, c); ' if t.o else 'let m = loan_exclusive_read(d1) { |z| f(a, c, z) }; '; eb=t.un('b','b')+t.end('b')
    kend=t.un('x','k')+t.end('k')
    P2={'終える':(lambda i:1,f'match m {{ Gone => {{ {eb}{fd}u8(0) }}, Here(x) => {{ {kend}{eb}{fd}u8(1) }}, }}'),
     'Here で終え忘れる':(lambda i:0,f'match m {{ Gone => {{ {eb}{fd}u8(0) }}, Here(x) => {{ {t.un("x","k")}{eb}{fd}u8(1) }}, }}'),
     'Here で前の ptr を読む':(lambda i:i in 'H?G',f'match m {{ Gone => {{ {eb}{fd}u8(0) }}, Here(x) => {{ {t.un("x","k")}let v = {rd("ar0")}; {t.end("k")}{eb}{fd}v }}, }}'),
     'Gone の後始末を、Here の後でもする（2度終える）':(lambda i:0,f'match m {{ Gone => {{ let e9 = loan_exclusive_read({"bd0" if t.o else "d1"}) {{ |x| destroy(ar0, x) }}; {eb}{fd}u8(0) }}, Here(x) => {{ {kend}{eb}{fd}u8(1) }}, }}')}
    if not t.o: P2['Gone で前の ptr を読む']=(lambda i:0,f'match m {{ Gone => {{ let v = {rd("ar0")}; {eb}{fd}v }}, Here(x) => {{ {kend}{eb}{fd}u8(1) }}, }}')
    for fn,(b,i) in V.items():
        for pr,(ok,post) in P2.items(): add('2 変種で返す',fn,pr,bool(ok(i)),t,f'fn f(a: Own, c: bool{z}) -> Cab {{ {b} }}\n'+go(open2(t,vc+post)))
# 3 LifetimeDomain を受け取る。根 a は d1、根 b は d2 の下
def two(body):
    e=lambda p,d:f'let {p}e = loan_exclusive_read({d}) {{ |x| destroy({p}r, x) }}; deallocate({p}a, erase_slot<N>({p}e)); '
    o=lambda p,d,k,i,x:f'match try_allocate_one<N>() {{ None => {{ {x}finalize_domain(d1); finalize_domain(d2); u8(0) }}, Some(g{p}) => {{ let OneBacking {{ allocation: {p}a, raw: {p}w }} = g{p}; let {p}p = into_slot<N>({p}w); let {p}r = loan_read({d}) {{ |s| initialize({p}p, N {{ k: u8({k}), next: {NO} }}, s) }}; {i} }}, }}'
    return 'let d1 = lifetime_domain(); let d2 = lifetime_domain(); '+o('a','d1',1,o('b','d2',2,body,e('a','d1')),'')
E3=lambda p,d:f'let {p}e = loan_exclusive_read({d}) {{ |x| destroy({p}r, x) }}; deallocate({p}a, erase_slot<N>({p}e)); '
DF={'d を返し e を閉じる':('finalize_domain(e); d','d'),'e を返し d を閉じる':('finalize_domain(d); e','e'),'選ぶ':('if (c) { finalize_domain(e); d } else { finalize_domain(d); e }','?'),'新しい Domain を返す':('finalize_domain(d); finalize_domain(e); lifetime_domain()','new')}
t=T(1)
for fn,(b,i) in DF.items():
    f=f'fn f(d: LifetimeDomain, e: LifetimeDomain, c: bool) -> LifetimeDomain {{ {b} }}\n'; call='let g = f(d1, d2, c); '
    for pr,(ok,body) in {
     '両方空にしてから渡す':(1,E3('a','d1')+E3('b','d2')+call+'finalize_domain(g); u8(1)'),
     'a を残して渡し、後で終える':(i=='d',E3('b','d2')+call+E3('a','g')+'finalize_domain(g); u8(1)'),
     'b を残して渡し、後で終える':(i=='e',E3('a','d1')+call+E3('b','g')+'finalize_domain(g); u8(1)'),
     'a を残して渡し、終えずに閉じる':(0,E3('b','d2')+call+'finalize_domain(g); u8(1)'),
     '結果を閉じ忘れる':(0,E3('a','d1')+E3('b','d2')+call+'u8(1)'),
     '渡した Domain を後で使う':(0,E3('a','d1')+E3('b','d2')+call+'finalize_domain(d1); finalize_domain(g); u8(1)')}.items():
        add('3 Domain を渡す',fn,pr,bool(ok),t,f+go(two(body)))
# 4 ptr、Allocation、Domain を別々に渡して、ほかの根が残る
G={'全部終える':('let e = loan_exclusive_read(d) { |x| destroy(r, x) }; deallocate(a, erase_slot<N>(e)); finalize_domain(d); u8(1)','fin'),
   '根だけ残して返す':('finalize_domain(d); deallocate(a, {let e = loan_exclusive_read(d) { |x| destroy(r, x) }; erase_slot<N>(e)}); u8(1)','x')}
f4='fn f(r: ptr<N>, a: Allocation, d: LifetimeDomain) -> u8 { let e = loan_exclusive_read(d) { |x| destroy(r, x) }; deallocate(a, erase_slot<N>(e)); finalize_domain(d); u8(1) }\n'
one2=lambda d:f'let d2 = lifetime_domain(); '
for pr,ok,body in(('残りなし',1,E3('b','d2')+'finalize_domain(d2); f(ar, aa, d1)'),
  ('別の Domain を渡す',0,'let v = f(ar, aa, d2); '+E3('b','d1')+'finalize_domain(d1); v'),
  ('別の根の確保を渡す',0,'let v = f(ar, ba, d1); let be = loan_exclusive_read(d2) { |x| destroy(br, x) }; deallocate(aa, erase_slot<N>(be)); finalize_domain(d2); v')):
    add('4 3つを別々に渡す','全部終える',pr,bool(ok),t,f4+go(two(body)))
SH=lambda body:two(body).replace('loan_read(d2) { |s| initialize(bp','loan_read(d1) { |s| initialize(bp')
add('4 3つを別々に渡す','全部終える','同じ Domain に別の根 b が残る',False,t,f4+go(SH('let v = f(ar, aa, d1); let be = loan_exclusive_read(d2) { |x| destroy(br, x) }; deallocate(ba, erase_slot<N>(be)); finalize_domain(d2); v')))
add('4 3つを別々に渡す','全部終える','同じ Domain の別の根 b を、先に終える',True,t,f4+go(SH(E3('b','d1')+'finalize_domain(d2); f(ar, aa, d1)')))
# 6 くり返しで、持ち主を関数に通す
t=T(1); K=t.un('k','k'); E=t.end('k'); EB=t.un('b','b')+t.end('b')
rd=lambda p:f'loan_read(kd) {{ |s| let q = ref_from_ptr(read, {p}, s); read(q@k) }}'
for fn,(b,info) in funs(t).items():
    if info.get('cross'): continue
    f=f'fn f(a: Own, b: Own, c: bool) -> Own {{ {b} }}\n'
    for nm,arg in(('前の人を1番目に','h, j'),('前の人を2番目に','j, h')):
        lp=f'let k = loop (h = a, i = u8(0)) {{ if (i < u8(2)) {{ match try_allocate_one<N>() {{ None => {{ break h; }}, Some(g) => {{ let OneBacking {{ allocation: ja, raw: jw }} = g; let jp = into_slot<N>(jw); let jd = lifetime_domain(); let jr = loan_read(jd) {{ |s| initialize(jp, N {{ k: u8(2), next: {NO} }}, s) }}; let j = {t.mk("jr","ja","u8(2)","jd")}; let h2 = f({arg}, c); continue(h2, i + u8(1)); }}, }} }} else {{ break h; }} }}; '
        r=info['root'] if arg[0]=='h' else {'a':'b','b':'a'}.get(info['root'],info['root'])
        for pr,ok,post in(('終える',1,K+E+EB+'u8(1)'),('終え忘れる',0,K+EB+'u8(1)'),('前の a で読む',r=='a',K+f'let v = {rd("ar0")}; '+E+EB+'v'),
          ('前の a で読み、番号に使う',r=='a' and not (info.get('k') and arg[0]=='h'),K+f'let v = {rd("ar0")}; '+E+EB+AT('v')),
          ('結果で読み、番号に使う',not info.get('k'),K+f'let v = {rd("kr")}; '+E+EB+AT('v')),('結果の番号を使う',info.get('n')!=1,K+E+EB+AT('kn')),('結果で書く',not info.get('ro'),K+'loan_read(kd) { |s| let q = ref_from_ptr(write, kr, s); store(q@k, u8(3)) }; '+E+EB+'u8(1)')):
            add('6 くり返し・'+nm,fn,pr,bool(ok),t,f+go(open2(t,lp+post)))
# 7 ref 越しに預ける
W_='w: ref<write,Cab>'; ENDX=lambda x:f'match {x} {{ Gone => {{ unit }}, Here(y{x}) => {{ {t.un("y"+x,"u"+x)}{t.end("u"+x)}unit }}, }}; '
for fn,b,i in(('入れ替えて、前の人を返す','replace(w, Cab::Here(o))',1),('そのまま返す','Cab::Here(o)',0),('条件で入れ替える','if (c) { replace(w, Cab::Here(o)) } else { Cab::Here(o) }',2)):
    f=f'fn f({W_}, o: Own, c: bool) -> Cab {{ {b} }}\n'; call='let x = Cab::Here(a); let r = loan_write(x) { |w| f(w, b, c) }; '
    see=lambda x,p:f'let v = match {x} {{ Gone => {{ u8(0) }}, Here(y{x}) => {{ {t.un("y"+x,"k")}let v1 = {rd(p)}; {t.end("k")}v1 }}, }}; '
    for pr,ok,post in(('両方終える',1,ENDX('r')+ENDX('x')+'u8(1)'),('預けた先を忘れる',0,ENDX('r')+'u8(1)'),('返った人を忘れる',0,ENDX('x')+'u8(1)'),
      ('返った人で a を読む',i==1,see('r','ar0')+ENDX('x')+'v'),('返った人で b を読む',i==0,see('r','br0')+ENDX('x')+'v'),('預けた先で a を読む',i==0,see('x','ar0')+ENDX('r')+'v'),('預けた先で b を読む',i==1,see('x','br0')+ENDX('r')+'v')):
        add('7 ref 越しに預ける',fn,pr,bool(ok),t,f+go(open2(t,call+post)))
def main():
    if sys.argv[1]=='show': x=L[int(sys.argv[2])]; print('#',*x[:4]); print(x[4]); return
    def one(K,x): q=subprocess.run([K,'--check','/dev/stdin'],input=x[4],capture_output=True,text=True); m=re.search(r'\[([A-Z0-9-]+)\]',q.stderr); return q.returncode,m and m[1]
    R={}
    for K in sys.argv[1:]:
        with ThreadPoolExecutor(4) as e: R[K]=list(e.map(lambda x:one(K,x),L))
    b=R[sys.argv[1]]; print(len(L),'本、悪',sum(not x[3] for x in L))
    col=collections.defaultdict(list)
    for x,(r,m) in zip(L,b): col[x[0],x[1].split('・')[0],x[2]].append((x[3],r==0))
    print('良が1つも通らない列（書き方が確かめられていない）:'); [print('  ',*k) for k,v in col.items() if any(g for g,_ in v) and not any(g and p for g,p in v)]
    print('良がない列:'); [print('  ',*k) for k,v in col.items() if not any(g for g,_ in v)]
    for K in sys.argv[1:]:
        print(K,dict(collections.Counter(('良' if x[3] else '悪')+' '+('受理' if r==0 else str(m)) for x,(r,m) in zip(L,R[K]))))
        for i,(x,(r,m)) in enumerate(zip(L,R[K])):
            if r==0 and not x[3]: print('  !!!',i,*x[:3])
            if r==0 and b[i][0]: print('  *** 本体なしだけ受理',i,*x[:3])
            if K==sys.argv[1] and r and x[3]: print('     断る良',i,*x[:3],m)
if __name__=='__main__': main()
