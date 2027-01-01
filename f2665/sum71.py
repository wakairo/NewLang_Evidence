"""PR 2671 への負例と対照：直和で運ぶ ptr（書いた先の値、札、鎖で遅れて届く物）と、直和で運ぶ持ち主。python3 sum71.py newlangc…  （名前の頭の `p.`＝ptr、`o.`＝持ち主）"""
import sys,collections,re
from concurrent.futures import ThreadPoolExecutor
import run
L=[]
IDX=lambda o:f'{{ let t = Array<u8,4> {{ u8(1), u8(2), u8(3), u8(4) }}; loan_read(t) {{ |q| read(element(array_span(q), usize({o}))) }} }}'
# --- ptr。T は u8 か struct。n0 の値は2、n1 の値は3
C={'sum':('sum X { Nil, Only(ptr<T>), }\n','X','X::Only(%s)','X::Nil','match %s { Nil => { %s }, Only(p) => { %s }, }'),
'nest':('sum Y { A, B(ptr<T>), }\nsum X { Nil, Deep(Y), }\n','X','X::Deep(Y::B(%s))','X::Nil','match %s { Nil => { %s }, Deep(y) => { match y { A => { u8(0) }, B(p) => { %s }, } }, }'),
'opt':('','Option<ptr<T>>','Option<ptr<T>>::Some(%s)','Option<ptr<T>>::None','match %s { None => { %s }, Some(p) => { %s }, }'),
'res':('','Result<ptr<T>,u8>','Result<ptr<T>,u8>::Ok(%s)','Result<ptr<T>,u8>::Err(u8(1))','match %s { Err(z) => { %s }, Ok(p) => { %s }, }')}
for kd,(DEC,X,F,NIL,M) in C.items():
  for T in ('u8','S'):
    fa='' if T=='u8' else '@b'; V=(lambda v:f'u8({v})') if T=='u8' else (lambda v:f'S {{ a: u16(1), b: u8({v}) }}')
    R=lambda p,d='dm':f'loan_read({d}) {{ |s| let r = ref_from_ptr(read, {p}, s); read(r{fa}) }}'
    W=lambda p,v,d='dm':f'loan_read({d}) {{ |s| let w = ref_from_ptr(write, {p}, s); store(w{fa}, u8({v})) }};'
    Mx=lambda k,some,none='u8(0)': M%(k,none,some)
    FN=f'''fn hit(k: {X}, d: ref<read, LifetimeDomain>, v: u8) -> u8 {{ {Mx('k',f'let w = ref_from_ptr(write, p, d); store(w{fa}, v); u8(1)')} }}
fn pick(c: bool, a: {X}, b: {X}) -> {X} {{ if (c) {{ a }} else {{ b }} }}
fn put(w: ref<write, {X}>, v: {X}) -> unit {{ store(w, v); }}
'''
    def prog(body,dead=()):
        nx=lambda i,b,ends:f'match try_allocate_one<T>() {{ None => {{ {ends} u8(0) }}, Some(g{i}) => {{ let OneBacking {{ allocation: h{i}, raw: y{i} }} = g{i}; let t{i} = into_slot<T>(y{i}); let n{i} = loan_read(dm) {{ |s| initialize(t{i}, {V(2+i)}, s) }}; {b} }}, }}'
        fr=lambda i:f'let x{i} = loan_exclusive_read(dm) {{ |z| destroy(n{i}, z) }}; '; er=lambda i:f'let f{i} = erase_slot<T>(x{i}); deallocate(h{i}, f{i}); '
        b=body+''.join(fr(i) for i in(0,1) if i not in dead)+er(0)+er(1)+'finalize_domain(dm); out'
        src=('struct S { a: u16, b: u8 }\n' if T=='S' else '')+DEC+FN+'export(c) fn go(c: bool, d: bool) -> u8 { let dm = lifetime_domain(); '+nx(0,nx(1,b,fr(0)+er(0)+'finalize_domain(dm);'),'finalize_domain(dm);')+' }\nfn main() -> unit { unit }\n'
        return re.sub(r'\bT\b',T,src)
    def P(n,ok,body,dead=()): L.append((f'p.{kd}.{T} {n}',ok,prog(body,dead)))
    f0,f1=F%'n0',F%'n1'; OUT=lambda o:f'let o = {o}; let out = {IDX("o")}; '
    IF=lambda a,b,k='k':f'let {k} = if (c) {{ {a} }} else {{ {b} }}; '
    for v,ok in((200,'悪'),(1,'良')):
        wr=lambda k='k':f'let j = {Mx(k,W("p",v)+" u8(1)")}; '
        P(f'選んで書く {v} n0',ok,IF(f0,f1)+wr()+OUT(R('n0'))); P(f'選んで書く {v} n1',ok,IF(f0,f1)+wr()+OUT(R('n1')))
        P(f'片方だけ書く {v} n0',ok,IF(f0,NIL)+wr()+OUT(R('n0'))); P(f'片方だけ書く {v} 別の n1','良',IF(f0,NIL)+wr()+OUT(R('n1')))
        P(f'先に読む {v}','良',IF(f0,f1)+f'let e = {R("n0")}; '+wr()+OUT('e'))
        P(f'直和から読む {v}',ok,IF(f0,f1)+W('n1',v)+OUT(Mx('k',R('p'))))
        P(f'関数で書く {v}',ok,IF(f0,f1)+f'let j = loan_read(dm) {{ |s| hit(k, s, u8({v})) }}; '+OUT(R('n1')))
        P(f'関数で選ぶ {v}',ok,f'let k = pick(c, {f0}, {f1}); '+wr()+OUT(R('n1')))
        P(f'置き場所を替える {v}',ok,f'let k = {f0}; if (c) {{ loan_write(k) {{ |w| store(w, {f1}) }}; }} else {{ unit }}; '+wr()+OUT(R('n1')))
        P(f'関数で置き場所を替える {v}',ok,f'let k = {f0}; if (c) {{ loan_write(k) {{ |w| put(w, {f1}) }}; }} else {{ unit }}; '+wr()+OUT(R('n1')))
        P(f'詰め直す {v}',ok,IF(f0,NIL)+f'let m = {Mx("k",f1,f0)}; '+wr('m')+OUT(R('n1')))
        P(f'2段で選ぶ {v}',ok,IF(f0,NIL,'k1')+f'let k = if (d) {{ k1 }} else {{ {f1} }}; '+wr()+OUT(R('n0')))
        for K in(2,3,5):
            vs=[f'c{i}' for i in range(K)]; ini=[f0]*(K-1)+[f1]
            lp=lambda use:f'loop ('+', '.join(f'{x}l = {x}' for x in vs)+f', i = u8(0)) {{ if (i >= u8({K})) {{ break unit; }} else {{ unit }}; {use} continue('+', '.join([f'c{i+1}l' for i in range(K-1)]+[f'c{K-1}l','i + u8(1)'])+'); }; '
            sh=lambda use:f'loop (i = u8(0)) {{ if (i >= u8({K})) {{ break unit; }} else {{ unit }}; {use} '+''.join(f'let g{i} = c{i+1}; loan_write(c{i}) {{ |w| store(w, g{i}) }}; ' for i in range(K-1))+'continue(i + u8(1)); }; '
            rp=lambda use:sh(use).replace('store(w, g','put(w, g')
            b0=lambda ini:''.join(f'let {x} = {y}; ' for x,y in zip(vs,ini))
            for w,fn,c0 in(('運ぶ',lp,'c0l'),('置く',sh,'c0'),('関数で置く',rp,'c0')):
                P(f'鎖{K} {w} 後で読む {v}',ok,b0(ini)+fn(f'let j = {Mx(c0,W("p",v)+" u8(1)")};')+OUT(R('n1')))
                P(f'鎖{K} {w} 中で読む {v}',ok,b0(ini)+fn(f'let a = {R("n1")}; let u = {IDX("a")}; let j = {Mx(c0,W("p",v)+" u8(1)")};')+OUT('u8(0)'))
                P(f'鎖{K} {w} 届いた物を読む {v}',ok,W('n1',v)+b0(ini)+fn(f'let j = {Mx(c0,"let a = "+R("p")+"; "+IDX("a"))};')+OUT('u8(0)'))
                P(f'鎖{K} {w} 札 {v}',ok,b0([f0]*(K-1)+[NIL])+fn(f'let j = {Mx(c0,"u8(1)",IDX(f"u8({v})"))};')+OUT('u8(0)'))
                P(f'鎖{K} {w} 逆の札 {v}',ok,b0([NIL]*(K-1)+[f1])+fn(f'let j = {Mx(c0,IDX(f"u8({v})"))};')+OUT('u8(0)'))
                if kd=='res' : 
                    er=lambda q:NIL.replace('u8(1)',f'u8({q})'); P(f'鎖{K} {w} 中の数 {v}',ok,b0([er(1)]*(K-1)+[er(v)])+fn(f'let j = {Mx(c0,"u8(1)",IDX("z"))};')+OUT('u8(0)'))
        P(f'来ない札と言い張る {v}',ok,IF(f0,NIL)+f'let j = {Mx("k","u8(1)",IDX(f"u8({v})"))}; '+OUT('j'))
    kil='let x0 = loan_exclusive_read(dm) { |z| destroy(n0, z) }; '
    P('終えた後に選んだ物を読む','悪',IF(f0,f1)+kil+OUT(Mx('k',R('p'))),(0,)); P('終えた後に空か別を読む','良',IF(f1,NIL)+kil+OUT(Mx('k',R('p'))),(0,))
    P('終えた後に関数で書く','悪',IF(f0,f1)+kil+'let j = loan_read(dm) { |s| hit(k, s, u8(1)) }; '+OUT('j'),(0,))
    P('借りの間に直和から書く','悪',IF(f0,f1)+f'let o = loan_read(dm) {{ |s| let r = ref_from_ptr(read, n0, s); let j = {Mx("k",f"let w = ref_from_ptr(write, p, s); store(w{fa}, u8(200)); u8(1)")}; read(r{fa}) }}; let out = {IDX("o")}; ')
# --- 持ち主
ONE=lambda i,no,b:f'match try_allocate_one<u8>() {{ None => {{ {no} u8(0) }}, Some(g{i}) => {{ let OneBacking {{ allocation: a{i}, raw: r{i} }} = g{i}; {b} }}, }}'
U='sum U { Nil, Num(u8), Full(K), }\n'
def O(n,ok,dec,body): L.append(('o.'+n,ok,dec+'export(c) fn go(c: bool, d: bool) -> u8 { '+body+' }\nfn main() -> unit { unit }\n'))
EAT=lambda un,full:f'fn eat(a: U) -> u8 {{ match a {{ Nil => {{ u8(0) }}, Num(z) => {{ z }}, Full(q) => {{ {un} {full} }}, }} }}\n'
TY={'dnum':('struct K { life: LifetimeDomain, n: u8 }\n','let K { life, n } = q; finalize_domain(life);',lambda i,v:f'K {{ life: lifetime_domain(), n: u8({v}) }}',0),
'grant':('struct K { al: Allocation, st: Storage, n: u8 }\n','let K { al, st, n } = q; deallocate(al, st);',lambda i,v:f'K {{ al: a{i}, st: r{i}, n: u8({v}) }}',1),
'grantdom':('struct K { al: Allocation, st: Storage, life: LifetimeDomain, n: u8 }\n','let K { al, st, life, n } = q; finalize_domain(life); deallocate(al, st);',lambda i,v:f'K {{ al: a{i}, st: r{i}, life: lifetime_domain(), n: u8({v}) }}',1)}
for t,(D,un,mk,al) in TY.items():
    def w(n,ok,body,more='',two=False):
        b=body.replace('let out =','let ou =')+f' let out = {IDX("ou")}; out'
        if al and two: b=ONE(0,'',ONE(1,'deallocate(a0, r0);',b))
        elif al: b=ONE(0,'',b)
        O(t+' '+n,ok,D+U+EAT(un,'n')+f'fn give(a: K) -> U {{ U::Full(a) }}\nfn same(a: U) -> U {{ a }}\nfn two(a: U, b: U) -> u8 {{ let x = eat(a); let y = eat(b); y }}\n'+('fn swp(w: ref<write, U>, v: U) -> U {{ replace(w, v) }}\n' if 'swp' in b else '')+more,b)
    E=lambda v,i=0:f'U::Full({mk(i,v)})'; loc=un.replace('n }','n: nn }')
    for v,ok in((200,'悪'),(2,'良')):
        w(f'関数の中の数 {v}',ok,f'let u = {E(v)}; let out = eat(u);'); w(f'関数2つ越し {v}',ok,f'let u = same(give({mk(0,v)})); let out = eat(u);')
        w(f'自分で開ける {v}',ok,f'let u = {E(v)}; let out = match u {{ Nil => {{ u8(0) }}, Num(z) => {{ u8(0) }}, Full(q) => {{ {un} {IDX("n")} }}, }};')
        w(f'札が数の方 {v}',ok,f'let q = {mk(0,2)}; {un} let u = U::Num(u8({v})); let out = eat(u);')
        w(f'片方だけ持つ {v}',ok,f'let q = {mk(0,2)}; let u = if (c) {{ U::Full(q) }} else {{ {un} U::Num(u8({v})) }}; let out = eat(u);')
        w(f'片方だけ持つ 自分で {v}',ok,f'let q = {mk(0,2)}; let u = if (c) {{ U::Full(q) }} else {{ {un} U::Num(u8({v})) }}; let out = match u {{ Nil => {{ u8(0) }}, Num(z) => {{ {IDX("z")} }}, Full(q) => {{ {un} u8(1) }}, }};')
        w(f'2つ {v}',ok,f'let u = {E(2)}; let t = {E(v,1)}; let out = two(u, t);',two=True)
        w(f'入れ替えて取り出す {v}',ok,f'let u = U::Nil; let x = loan_write(u) {{ |w| replace(w, {E(v)}) }}; let j = eat(x); let out = eat(u);')
        w(f'関数で入れ替える {v}',ok,f'let u = {E(v)}; let x = loan_write(u) {{ |w| swp(w, U::Nil) }}; let j = eat(u); let out = eat(x);')
    w('終え忘れ','悪',f'let u = {E(2)}; let out = u8(1);'); w('二重','悪',f'let u = {E(2)}; let j = eat(u); let out = eat(u);'); w('中身も終える','悪',f'let q = {mk(0,2)}; let u = U::Full(q); let j = eat(u); {un} let out = u8(1);')
    w('二重に渡す','悪',f'let u = {E(2)}; let out = two(u, u);'); w('片方だけ終える','悪',f'let u = {E(2)}; let out = if (c) {{ eat(u) }} else {{ u8(1) }};'); w('両方で終える','良',f'let u = {E(2)}; let out = if (c) {{ eat(u) }} else {{ let j = eat(u); u8(1) }};')
    w('開けて終え忘れ','悪',f'let u = {E(2)}; let out = match u {{ Nil => {{ u8(0) }}, Num(z) => {{ u8(0) }}, Full(q) => {{ u8(1) }}, }};')
    w('片方だけ持つ 両方で終える 忘れ','悪',f'let q = {mk(0,2)}; let u = if (c) {{ U::Full(q) }} else {{ U::Num(u8(1)) }}; let out = eat(u);')
    w('片方だけ持つ 終えない','悪',f'let q = {mk(0,2)}; let u = if (c) {{ U::Full(q) }} else {{ {un} U::Num(u8(1)) }}; let out = u8(1);')
    w('入れ替えて古い物を捨てる','悪',f'let u = {E(2)}; loan_write(u) {{ |w| let o = replace(w, U::Nil); unit }}; let out = eat(u);'); w('上書き','悪',f'let u = {E(2)}; loan_write(u) {{ |w| store(w, U::Nil) }}; let out = eat(u);')
    w('入れ替えて両方終える','良',f'let u = {E(2)}; let x = loan_write(u) {{ |w| replace(w, {E(2,1)}) }}; let j = eat(u); let out = eat(x);',two=True); w('入れ替えて片方だけ','悪',f'let u = {E(2)}; let x = loan_write(u) {{ |w| replace(w, {E(2,1)}) }}; let out = eat(x);',two=True)
    w('定義の漏れ','悪',f'let u = {E(2)}; let out = bad(u);','fn bad(a: U) -> u8 { match a { Nil => { u8(0) }, Num(z) => { u8(0) }, Full(q) => { u8(1) }, } }\n')
    w('定義の片方の漏れ','悪',f'let u = {E(2)}; let out = bad(u, c);',f'fn bad(a: U, k: bool) -> u8 {{ match a {{ Nil => {{ u8(0) }}, Num(z) => {{ u8(0) }}, Full(q) => {{ if (k) {{ {un} u8(1) }} else {{ u8(2) }} }}, }} }}\n')
    w('定義の早い return','悪',f'let u = {E(2)}; let out = bad(u, c);',f'fn bad(a: U, k: bool) -> u8 {{ if (k) {{ return u8(1); }} else {{ unit }}; eat(a) }}\n'); w('定義の早い return 終える','良',f'let u = {E(2)}; let out = bad(u, c);',f'fn bad(a: U, k: bool) -> u8 {{ if (k) {{ return eat(a); }} else {{ unit }}; eat(a) }}\n')
    w('くり返しで二重','悪',f'let u = {E(2)}; loop (i = u8(0)) {{ if (i >= u8(2)) {{ break unit; }} else {{ unit }}; let j = eat(u); continue(i + u8(1)); }}; let out = u8(1);')
    w('くり返しで運ぶ','良',f'let u = {E(2)}; let x = loop (v = u, i = u8(0)) {{ if (i >= u8(2)) {{ break v; }} else {{ unit }}; continue(same(v), i + u8(1)); }}; let out = eat(x);')
    w('くり返しで運んで捨てる','悪',f'let u = {E(2)}; let x = loop (v = u, i = u8(0)) {{ if (i >= u8(2)) {{ break v; }} else {{ unit }}; continue(U::Nil, i + u8(1)); }}; let out = eat(x);')
    if al: w('別の Storage','悪','let u = '+E(2).replace('st: r0','st: r1')+'; let t = '+E(2,1).replace('st: r1','st: r0')+'; let out = two(u, t);',two=True); w('別の Storage 自分で','悪','let u = '+E(2).replace('st: r0','st: r1')+'; let t = '+E(2,1).replace('st: r1','st: r0')+f'; let j = eat(u); let out = eat(t);',two=True)
# Domain の下に根が残る、Domain と ptr の関係
KL='struct K { life: LifetimeDomain, at: ptr<u8> }\n'; RDQ='let K { life, at } = q; let n = loan_read(life) { |s| let r = ref_from_ptr(read, at, s); read(r) }; finalize_domain(life);'
G2=lambda b:'let dm = lifetime_domain(); '+ONE(0,'finalize_domain(dm);','let t0 = into_slot<u8>(r0); let n0 = loan_read(dm) { |s| initialize(t0, u8(2), s) }; '+b)
END='let x0 = loan_exclusive_read(%s) { |z| destroy(n0, z) }; let f0 = erase_slot<u8>(x0); deallocate(a0, f0); '
KD='struct K { life: LifetimeDomain, n: u8 }\n'; UD='let K { life, n } = q; finalize_domain(life);'
for D0 in(('named',KD+U+EAT(UD,'n'),'U::Full(K { life: dm, n: u8(1) })'),('plain','sum U { Nil, Num(u8), Full(LifetimeDomain), }\n'+EAT('finalize_domain(q);','u8(1)'),'U::Full(dm)')):
    n,dd,v=D0; O(f'根が残る Domain を渡す {n}','悪',dd,G2(f'let u = {v}; let o = eat(u); let e = lifetime_domain(); '+END%'e'+'finalize_domain(e); o')); O(f'根を終えてから渡す {n}','良',dd,G2(END%'dm'+f'let u = {v}; eat(u)'))
    O(f'Domain を渡した後に読む {n}','悪',dd,G2(f'let u = {v}; let o = eat(u); let y = loan_read(dm) {{ |s| let r = ref_from_ptr(read, n0, s); read(r) }}; y'))
    O(f'Domain が2つの道 {n}','悪',dd,G2(f'let u = if (c) {{ {v} }} else {{ U::Nil }}; let o = eat(u); '+END%'dm'+'o'))
DT=lambda s:'let K { life, at } = q; let n = loan_read(life) { |s| let r = ref_from_ptr(read, at, s); read(r) }; let e = loan_exclusive_read(life) { |z| destroy(at, z) }; finalize_domain(life); '
KA='struct K { at: ptr<u8>, al: Allocation, st: LifetimeDomain, m: LifetimeDomain }\n'; UA='let K { at, al, st, m } = q; let n = loan_read(st) { |s| let r = ref_from_ptr(read, at, s); read(r) }; let e = loan_exclusive_read(st) { |z| destroy(at, z) }; let f = erase_slot<u8>(e); finalize_domain(st); finalize_domain(m); deallocate(al, f);'
for n,ok,v,pre in(('正しい組','良','K { at: n0, al: a0, st: dm, m: e }',''),('Domain が逆','悪','K { at: n0, al: a0, st: e, m: dm }','')):
    O(f'Domain 2つの持ち主 {n}',ok,KA+U+EAT(UA,'n'),G2(f'let e = lifetime_domain(); let u = U::Full({v}); let o = eat(u); '+IDX('o'))); O(f'Domain 2つの持ち主 自分で {n}',ok,KA+U,G2(f'let e = lifetime_domain(); let u = U::Full({v}); match u {{ Nil => {{ u8(0) }}, Num(z) => {{ u8(0) }}, Full(q) => {{ {UA} {IDX("n")} }}, }}'))
O('Domain 2つの持ち主 範囲外','悪',KA+U+EAT(UA,'n'),G2('let e = lifetime_domain(); loan_read(dm) { |s| let w = ref_from_ptr(write, n0, s); store(w, u8(200)) }; let u = U::Full(K { at: n0, al: a0, st: dm, m: e }); let o = eat(u); '+IDX('o')))
SH='struct K { at: ptr<u8>, al: Allocation }\n'
US='let K { at, al } = q; let n = loan_read(dm) { |s| let r = ref_from_ptr(read, at, s); read(r) }; let e = loan_exclusive_read(dm) { |z| destroy(at, z) }; let f = erase_slot<u8>(e); deallocate(al, f);'
MS=lambda u,b=IDX('n'):f'match {u} {{ Nil => {{ u8(0) }}, Num(z) => {{ u8(0) }}, Full(q) => {{ {US} {b} }}, }}'
G3=lambda b:'let dm = lifetime_domain(); '+ONE(0,'finalize_domain(dm);',ONE(1,'deallocate(a0, r0); finalize_domain(dm);','let t0 = into_slot<u8>(r0); let n0 = loan_read(dm) { |s| initialize(t0, u8(2), s) }; let t1 = into_slot<u8>(r1); let n1 = loan_read(dm) { |s| initialize(t1, u8(3), s) }; '+b))
SU=lambda i,j:f'U::Full(K {{ at: n{i}, al: a{j} }})'
for n,ok,x,y,pre in(('正しい組','良',SU(0,0),SU(1,1),''),('確保が逆','悪',SU(0,1),SU(1,0),''),('先に範囲外を書く','悪',SU(0,0),SU(1,1),'loan_read(dm) { |s| let w = ref_from_ptr(write, n0, s); store(w, u8(200)) }; ')):
    O(f'外の Domain の根 {n}',ok,SH+U,G3(pre+f'let u = {x}; let v = {y}; let o = {MS("u")}; let o2 = {MS("v").replace("match u","match v")}; finalize_domain(dm); o'))
O('外の Domain の根 先にDomainを終える','悪',SH+U,G3(f'let u = {SU(0,0)}; let v = {SU(1,1)}; finalize_domain(dm); u8(0)'))
if __name__=='__main__':
    pre=[a[1:] for a in sys.argv[1:] if a[0]=='='] ; G=[g for g in L if not pre or any(p in g[0] for p in pre)]; V='-v' in sys.argv
    for k in [a for a in sys.argv[1:] if a[0] not in '-=']:
        with ThreadPoolExecutor(4) as p: R=list(p.map(lambda g: run.run(k,g[2]),G))
        c=collections.Counter(); dg=collections.defaultdict(list); print('##',k,len(G))
        for (n,ok,t),(q,lb,g,r) in zip(G,R):
            c[n[:2]+ok+('受理' if q==0 else '断る')]+=1; f=''
            if ok=='悪' and (q==0 or lb==0): f='!!! 誤受理 '+r[:150]
            elif r and r!='動いた': f='!!! '+r
            elif (q==0)!=(lb==0): f='食い違い'
            elif q not in(0,3) or 'INTERNAL' in g: f=f'異常 {q}'
            if f or V: print(f,ok,n,q,lb,g)
            if q: dg[ok+' '+n[:2]+g].append(n)
        print(dict(c))
        for a,b in sorted(dg.items()): print('  ',a,len(b),b[:2])
