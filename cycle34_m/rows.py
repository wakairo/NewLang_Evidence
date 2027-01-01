"""要約の一覧（#2596）を、行ごとに最小の例で確かめる。使い方: rows.py NEWLANGC
各行: f=元の関数、s=「要約に書ける事だけ」を本体にした関数（h は知らない値、assert は示した事実）、
呼ぶ側の正しい例と誤った例。s で正しい例が通り誤りが断られれば、その要約の語で足りる。
出力: 元で正しい例／誤り、要約の版で正しい例／誤り、元の版で本体を開いた理由。"""
import subprocess,sys,re,json,tempfile
N=sys.argv[1]; D=tempfile.mkdtemp()
H='unchecked extern(c) fn h() -> u8;\nunchecked extern(c) fn hb() -> bool;\n'
NODE='struct Node { next: Option<ptr<Node>>, v: u8 }\n'
def run(s):
    f=D+'/x.nl'; open(f,'w').write(s)
    r=subprocess.run([N,'--audit-summaries',f],capture_output=True,text=True); k=subprocess.run([N,'--check',f],capture_output=True,text=True)
    m=re.search(r'\[([A-Z0-9-]+)\]',k.stderr+k.stdout); o=sorted({x['opened'] for l in r.stdout.split('\n') if l.startswith('{"definition"') for x in[json.loads(l)] if x['opened'] and not x['opened'].startswith('an entry')})
    return ('通る' if not k.returncode else m[1] if m else '?'+k.stderr[:80]),o
E='export(c) fn go(a: u8, c: bool) -> u8 { '
R=[]
def row(n,f,s,good,bad,pre=''): R.append((n,pre,f,s,good,bad))
LD='loan_write(v) { |w| '
row('計算の答え（式をそのまま載せる）','fn f(a: u8) -> u8 { a / u8(4) }','fn f(a: u8) -> u8 { a / u8(4) }',E+'let z = f(u8(31)); z - u8(2) }',E+'let z = f(u8(31)); z - u8(8) }')
row('計算の答え（範囲と大小だけ、呼ぶ側で確かめる）','fn f(a: u8) -> u8 { a / u8(4) }','fn f(a: u8) -> u8 { let r = h(); assert(r <= u8(63)); assert(r <= a); r }',E+'let z = f(u8(31)); if (z >= u8(2)) { z - u8(2) } else { u8(0) } }',E+'let z = f(u8(31)); z - u8(8) }')
row('計算の答え（範囲と大小だけ、確かめない）','fn f(a: u8) -> u8 { a / u8(4) }','fn f(a: u8) -> u8 { let r = h(); assert(r <= u8(63)); assert(r <= a); r }',E+'let z = f(u8(31)); z - u8(2) }',E+'let z = f(u8(31)); z - u8(8) }')
row('前の値','fn f(s: ref<write,u8>, v: u8) -> u8 { replace(s, v) }','fn f(s: ref<write,u8>, v: u8) -> u8 { let o = read(s); store(s, v); o }',E+'let v = u8(3); let o = '+LD+'f(w, u8(7)) }; o + u8(200) }',E+'let v = u8(99); let o = '+LD+'f(w, u8(7)) }; o + u8(200) }')
row('置いた値','fn f(s: ref<write,u8>, v: u8) -> unit { let z = replace(s, v); unit }','fn f(s: ref<write,u8>, v: u8) -> unit { store(s, v) }',E+'let v = u8(99); '+LD+'f(w, u8(7)) }; v + u8(200) }',E+'let v = u8(3); '+LD+'f(w, u8(99)) }; v + u8(200) }')
row('置いた値（値が分からない版）','fn f(s: ref<write,u8>, v: u8) -> unit { let z = replace(s, v); unit }','fn f(s: ref<write,u8>, v: u8) -> unit { store(s, h()) }',E+'let v = u8(99); '+LD+'f(w, u8(7)) }; v + u8(200) }',E+'let v = u8(3); '+LD+'f(w, u8(99)) }; v + u8(200) }')
row('積の一部','fn f(a: u8, b: u8) -> P { let z = a; P { x: b, y: z } }','fn f(a: u8, b: u8) -> P { P { x: b, y: a } }',E+'let P { x, y } = f(u8(3), u8(250)); y + u8(200) }',E+'let P { x, y } = f(u8(3), u8(250)); x + u8(200) }','struct P { x: u8, y: u8 }\n')
row('直和の腕ごとの範囲','fn f(a: u8) -> Option<u8> { if (a < u8(50)) { Option<u8>::Some(a) } else { Option<u8>::None } }','fn f(a: u8) -> Option<u8> { if (hb()) { assert(a < u8(50)); Option<u8>::Some(a) } else { Option<u8>::None } }',E+'match f(a) { None => { u8(0) }, Some(x) => { x + u8(200) }, } }',E+'match f(a) { None => { u8(0) }, Some(x) => { x + u8(210) }, } }')
ALIAS='fn f(a: ref<write,u8>, b: ref<read,u8>) -> u8 { store(a, u8(9)); read(b) }'
row('同じ場所（重なり方を分けない弱い版）',ALIAS,'fn f(a: ref<write,u8>, b: ref<read,u8>) -> u8 { let o = read(b); store(a, u8(9)); if (hb()) { u8(9) } else { o } }',E+'let v = u8(99); let o = loan_write(v) { |w| f(w, w) }; o + u8(200) }',E+'let v = u8(3); let o = loan_write(v) { |w| f(w, w) }; o + u8(250) }')
row('同じ場所（重なり方ごとの版）',ALIAS,'fn f(a: ref<write,u8>, b: ref<read,u8>) -> u8 { let o = read(b); store(a, u8(9)); o }\nfn f_same(a: ref<write,u8>) -> u8 { store(a, u8(9)); u8(9) }',E+'let v = u8(99); let o = loan_write(v) { |w| f(w, w) }; o + u8(200) }',E+'let v = u8(3); let o = loan_write(v) { |w| f(w, w) }; o + u8(250) }')
row('別の場所',ALIAS,'fn f(a: ref<write,u8>, b: ref<read,u8>) -> u8 { let o = read(b); store(a, u8(9)); o }',E+'let v = u8(99); let u = u8(3); let o = loan_write(v) { |w| loan_read(u) { |x| f(w, x) } }; o + u8(200) }',E+'let v = u8(3); let u = u8(99); let o = loan_write(v) { |w| loan_read(u) { |x| f(w, x) } }; o + u8(200) }')
row('条件と効果（引数の bool）','fn f(w: ref<write,u8>, p: bool) -> unit { if (p) { store(w, u8(200)) } else { unit } }','fn f_true(w: ref<write,u8>) -> unit { store(w, u8(200)) }\nfn f(w: ref<write,u8>, p: bool) -> unit { match_bool }',E+'let v = u8(3); '+LD+'f(w, c) }; if (c) { u8(0) } else { v + u8(200) } }',E+'let v = u8(3); '+LD+'f(w, c) }; if (c) { v + u8(200) } else { u8(0) } }')
FIX='sum Sh { Two(u8), No }\n'
row('条件と効果（入口の変種）','fn f(w: ref<write,Sh>) -> unit { match w { Two(q) => { unit }, No => { store(w, Sh::Two(u8(0))) }, } }','fn f_no(w: ref<write,Sh>) -> unit { store(w, Sh::Two(h())) }\nfn f(w: ref<write,Sh>) -> unit { match w { Two(q) => { unit }, No => { f_no(w) }, } }',E+'let v = Sh::Two(a); '+LD+'match w { Two(r) => { f(w); read(r) }, No => { u8(0) }, } } }',E+'let v = Sh::No; '+LD+'match w { Two(r) => { store(w, Sh::No); f(w); read(r) }, No => { u8(0) }, } } }',FIX)
row('結果の bool が比べの答え','fn f(a: u8) -> bool { a < u8(50) }','fn f(a: u8) -> bool { if (hb()) { assert(a < u8(50)); true } else { assert(a >= u8(50)); false } }',E+'if (f(a)) { a + u8(200) } else { u8(0) } }',E+'if (f(a)) { u8(0) } else { a + u8(200) } }')
row('配列の長さと番号の組','fn f(x: ref<read,Array<u8,4>>, k: usize) -> Option<usize> { if (k < usize(4)) { Option<usize>::Some(k) } else { Option<usize>::None } }','fn f(x: ref<read,Array<u8,4>>, k: usize) -> Option<usize> { if (hb()) { assert(k < usize(4)); Option<usize>::Some(k) } else { Option<usize>::None } }','export(c) fn go(k: usize) -> u8 { let v = Array<u8,4>{u8(1),u8(2),u8(3),u8(4)}; loan_read(v) { |r| match f(r, k) { None => { u8(0) }, Some(i) => { read(element(array_span(r), i)) }, } } }','export(c) fn go(k: usize) -> u8 { let v = Array<u8,4>{u8(1),u8(2),u8(3),u8(4)}; loan_read(v) { |r| match f(r, k) { None => { u8(0) }, Some(i) => { read(element(array_span(r), i + usize(1))) }, } } }')
SPC='export(c) fn go(nonnull x: span<read,u8>, nonnull y: span<read,u8>, k: usize) -> u8 { match f(x, k) { None => { u8(0) }, Some(i) => { read(element(%s, i)) }, } }'
row('実行時の長さと番号の組','fn f(x: span<read,u8>, k: usize) -> Option<usize> { if (k < len(x)) { Option<usize>::Some(k) } else { Option<usize>::None } }','fn f(x: span<read,u8>, k: usize) -> Option<usize> { if (hb()) { assert(k < len(x)); Option<usize>::Some(k) } else { Option<usize>::None } }',SPC%'x',SPC%'y')
THREE='fn f(a: ref<write,u8>, b: ref<write,u8>, c: ref<read,u8>) -> u8 { store(a, u8(9)); store(b, u8(7)); read(c) }'
T2='let v = u8(99); let u = u8(3); let o = loan_write(v) { |w| loan_write(u) { |x| f(%s) } }; o + u8(%d) }'
row('同じ場所、引数3個（bとcが同じ）',THREE,'fn f_same(a: ref<write,u8>, b: ref<write,u8>) -> u8 { store(a, u8(9)); store(b, u8(7)); u8(7) }',E+T2%('w, x, x',248),E+T2%('w, x, x',249))
row('0か引数の数か','fn f(o: Option<u8>) -> u8 { match o { None => { u8(0) }, Some(x) => { x }, } }','fn f(o: Option<u8>) -> u8 { match o { None => { u8(0) }, Some(x) => { if (hb()) { u8(0) } else { x } }, } }',E+'f(if (c) { Option<u8>::Some(u8(5)) } else { Option<u8>::None }) + u8(250) }',E+'f(if (c) { Option<u8>::Some(u8(5)) } else { Option<u8>::None }) + u8(251) }')
row('循環','fn f(n: u8, s: ref<write,u8>) -> u8 { if (n == u8(0)) { u8(0) } else { store(s, n); f(n - u8(1), s) } }','fn f(n: u8, s: ref<write,u8>) -> u8 { store(s, h()); h() }',E+'let v = u8(3); let u = u8(3); let o = '+LD+'f(a, w) }; u + u8(200) }',E+'let v = u8(3); let o = '+LD+'f(a, w) }; v + u8(200) }')
row('Cの関数','','',E+'let r = h(); if (r < u8(50)) { r + u8(200) } else { u8(0) } }',E+'h() + u8(200) }')
row('正常に戻らない','fn f(a: u8) -> u8 { loop (i = a) { continue(i); } }','fn f(a: u8) -> u8 { loop (i = a) { continue(i); } }',E+'if (a < u8(50)) { a + u8(200) } else { f(a) } }',E+'if (a < u8(50)) { f(a) } else { a + u8(200) } }')
row('linkを持つ値、たどらない','fn f(w: ref<write,Node>) -> unit { store(w@v, u8(9)) }','fn f(w: ref<write,Node>) -> unit { store(w@v, u8(9)) }',E+'let n = Node { next: Option<ptr<Node>>::None, v: u8(99) }; loan_write(n) { |w| f(w) }; loan_read(n) { |r| read(r@v) } + u8(200) }',E+'let n = Node { next: Option<ptr<Node>>::None, v: u8(9) }; loan_write(n) { |w| f(w) }; loan_read(n) { |r| read(r@v) } + u8(250) }',NODE)
# link と ptr。1つのDomain s の下に x(1) → y(2)、どこからも指されない z(3)
ND='Node { next: %s, v: u8(%d) }'
def world(use,end=''):
    o='export(c) fn go(a: u8, c: bool) -> u8 { let d = lifetime_domain(); let r = '
    c='{ let u = finalize_domain(d); u8(0) }'
    def fr(n): return f'let e{n} = loan_exclusive_read(d) {{ |k| destroy({n}, k) }}; deallocate(m{n}, erase_slot<Node>(e{n})); '
    b=f'loan_read(d) {{ |s| {use} }}'
    for n,nx,v,done in(('x','Option<ptr<Node>>::Some(y)',1,'xyz'),('y','Option<ptr<Node>>::None',2,'yz'),('z','Option<ptr<Node>>::None',3,'z')):
        b=f'match try_allocate_one<Node>() {{ None => {{ u8(0) }}, Some(g{n}) => {{ let OneBacking {{ allocation: m{n}, raw: r{n} }} = g{n}; let s{n} = into_slot<Node>(r{n}); let {n} = loan_read(d) {{ |s| initialize(s{n}, {ND%(nx,v)}, s) }}; let w{n} = {b}; {fr(n)}w{n} }}, }}'
    return o+b+'; finalize_domain(d); r }'
G='fn g(p: ptr<Node>, s: ref<read,LifetimeDomain>) -> u8 { let r = ref_from_ptr(read, p, s); read(r@v) }\n'
S='s: ref<read,LifetimeDomain>'
V='(let r = ref_from_ptr(read, %s, s); read(r@v))'
def rd(n,k): return f'let q{n} = ref_from_ptr(read, {n}, s); let t = read(q{n}@v); t + u8({k})'
PT='fn f(p: ptr<Node>, '+S+') -> unit { let w = ref_from_ptr(write, p, s); store(w@v, u8(9)) }'
row('ptr の指す先だけ',PT,PT,world('f(x, s); '+rd('y',250)),world('f(y, s); '+rd('y',250)),NODE)
LK='fn f(p: ptr<Node>, '+S+') -> unit { let w = ref_from_ptr(read, p, s); match read(w@next) { None => { unit }, Some(q) => { let t = ref_from_ptr(write, q, s); store(t@v, u8(9)) }, } }'
LS='fn f_at(q: Option<ptr<Node>>, '+S+') -> unit { match q { None => { unit }, Some(q) => { let t = ref_from_ptr(write, q, s); store(t@v, u8(9)) }, } }\nfn f(p: ptr<Node>, '+S+') -> unit { let w = ref_from_ptr(read, p, s); let q = read(w@next); f_at(q, s) }'
row('link の先（入口の next を名指す）',LK,LS,world('f(x, s); '+rd('z',250)),world('f(x, s); '+rd('y',250)),NODE)
ALL='fn havoc(p: ptr<Node>, '+S+', n: u8) -> unit { let w = ref_from_ptr(write, p, s); store(w@v, n) }'
row('link の先（Domainの全部を忘れる）',LK,ALL,world('f(x, s); '+rd('z',250)),world('f(x, s); '+rd('y',250)),NODE)
CH='fn f(c: bool, l: ptr<Node>, r: ptr<Node>) -> ptr<Node> { if (c) { l } else { r } }'
CS='fn f(c: bool, l: ptr<Node>, r: ptr<Node>) -> ptr<Node> { if (hb()) { l } else { r } }'
row('ptr を選ぶ',CH,CS,world('let k = f(c, x, y); let w = ref_from_ptr(write, k, s); store(w@v, u8(9)); '+rd('z',250)),world('let k = f(c, x, y); let w = ref_from_ptr(write, k, s); store(w@v, u8(9)); '+rd('y',250)),NODE)
DO='fn f(d: LifetimeDomain) -> unit { finalize_domain(d) }'
row('Domain を受け取る',DO,DO,E+'let d = lifetime_domain(); f(d); u8(0) }',world('u8(0)').replace('let ex =','f(d); let ex ='),NODE)
PF='fn f(s: ref<write,u8>) -> u8 { let p = ptr_from_ref(s); store(s, u8(9)); u8(1) }'
row('名前の無い効果（ptr_from_ref）',PF,'fn f(s: ref<write,u8>) -> u8 { store(s, u8(9)); u8(1) }',E+'let v = u8(3); let u = u8(3); let o = loan_write(v) { |w| f(w) }; u + u8(200) }',E+'let v = u8(3); let o = loan_write(v) { |w| f(w) }; v + u8(250) }')
row('名前の無い効果（貸してよい場所の前提）',PF,'fn f(s: ref<write,u8>) -> u8 { store(s, u8(9)); u8(1) }',E+'let v = u8(3); loan_write(v) { |w| f(w) } }','export(c) fn go() -> u8 { match try_heap_array<u8>(usize(4)) { None => { u8(0) }, Some(h) => { let o = loan_write(h) { |r| f(element(array_span(r), usize(0))) }; release_heap(h); o }, } }')
for n,pre,f,s,good,bad in R:
    if 'match_bool' in s: s='fn f(w: ref<write,u8>, p: bool) -> unit { if (p) { store(w, u8(200)) } else { unit } }'
    a=[run(H+pre+f+'\n'+g+'\n') for g in(good,bad)]; g2,b2=(x.replace('f(w, w)','f_same(w)').replace('f(w, x, x)','f_same(w, x)') if 'f_same' in s else x.replace('f(x, s);','havoc(x, s, a); havoc(y, s, a); havoc(z, s, a);') if 'fn havoc' in s else x for x in(good,bad)); b=[run(H+pre+s+'\n'+g+'\n') for g in(g2,b2)]
    print('|',n,'|',a[0][0],'|',a[1][0],'|',b[0][0],'|',b[1][0],'|',', '.join(a[0][1]) or '要約だけ','|',', '.join(b[0][1]) or '要約だけ','|')
