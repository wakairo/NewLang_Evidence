"""要約（#2596）：効果か関係を1つ落とすと、呼ぶ側の答えが変わる組。段Aの試作を見る前に固定した。
python3 effects.py newlangc [--write]    --write で、今の答えを effects.tsv に固定する。普段はそれと比べる
python3 effects.py --dump フォルダ       全部のプログラムを書き出す（比べる道具に渡す）。名前は 種類/例/形/有|無.nl
「有」は効果（か、間違った関係）のある本体。断るのが正しい。「無」はその1か所だけを変えた本体。受理されれば、その組は落とした効果を見つける力がある"""
import sys,os,re,subprocess,tempfile,itertools,collections
from concurrent.futures import ThreadPoolExecutor
D='''struct P { i: usize, j: usize }
struct Q { p: P, k: usize }
sum V { A(usize), B, }
struct T { data: HeapArray<usize>, used: usize }
struct T2 { t: T, k: usize }
struct Node { next: Option<ptr<Node>>, payload: usize }
unchecked extern(c) fn outside(a: ref<write,usize>) -> unit;
'''
CALL=re.compile(r'(?<![\w)])@')   # 前に名前が無い @ だけが呼出し。欄の @ と分ける
X=', c: bool, n: usize'; Z=', c, n'
HA='match try_heap_array<usize>(usize(4)) { None => { %s }, Some(hb) => { %s }, };'
def tbox(use): return HA%('unit','let t = T { data: hb, used: usize(1) }; '+use+' let T { data, used } = t; release_heap(data); unit')
def node(use): return 'match try_allocate_one<Node>() { None => { unit }, Some(w1) => { let OneBacking { allocation: a, raw } = w1; let s = into_slot<Node>(raw); let d = lifetime_domain(); let p = loan_read(d) { |x| initialize(s, Node { next: Option<ptr<Node>>::None, payload: usize(7) }, x) }; '+use+' let k = loan_exclusive_read(d) { |x| destroy(p, x) }; let f = erase_slot<Node>(k); finalize_domain(d); deallocate(a, f); unit }, };'
G='let g = Array<usize,4>{usize(1), usize(1), usize(1), usize(1)}; '
RT='let q = usize(9) / r;'
SW='match try_heap_array<usize>(usize(4)) { None => { unit }, Some(hb) => { release_heap(replace(%s, hb)); unit }, };'
# 種類, 例, 仮引数, 渡す物, 効果, 効果の無い形, 呼ぶ側（@ が呼出し）
E=[
('変更','ref の先','a: ref<write,usize>','z','store(a, usize(0));','','let r = usize(1); loan_write(r) { |z| @ }; '+RT),
('変更','読むだけに見える置換え','a: ref<write,usize>','z','let o = replace(a, usize(0));','','let r = usize(1); loan_write(r) { |z| @ }; '+RT),
('変更','欄','a: ref<write,P>','z','store(a@i, usize(0));','store(a@j, usize(0));','let r = P { i: usize(1), j: usize(1) }; loan_write(r) { |z| @ }; let q = { let w = r@i; usize(9) / w };'),
('変更','全体で欄','a: ref<write,P>','z','store(a, P { i: usize(0), j: usize(1) });','','let r = P { i: usize(1), j: usize(1) }; loan_write(r) { |z| @ }; let q = { let w = r@i; usize(9) / w };'),
('変更','奥の欄','a: ref<write,Q>','z','let w = a@p; store(w@j, usize(0));','let w = a@p; store(w@i, usize(0));','let r = Q { p: P { i: usize(1), j: usize(1) }, k: usize(1) }; loan_write(r) { |z| @ }; let q = { let w = r@p; let u = w@j; usize(9) / u };'),
('変更','配列の要素','a: ref<write,usize>','element(array_span(z), usize(2))','store(a, usize(0));','','let r = g; loan_write(r) { |z| @ }; let v = loan_read(r) { |z| usize(9) / read(element(array_span(z), usize(2))) };'),
('変更','配列全体を渡して1つ','a: ref<write,Array<usize,4>>','z','store(element(array_span(a), usize(2)), usize(0));','','let r = g; loan_write(r) { |z| @ }; let v = loan_read(r) { |z| usize(9) / read(element(array_span(z), usize(2))) };'),
('変更','分からない添字','a: ref<write,Array<usize,4>>','z','store(element(array_span(a), n % usize(4)), usize(0));','','let r = g; loan_write(r) { |z| @ }; let v = loan_read(r) { |z| usize(9) / read(element(array_span(z), usize(2))) };'),
('変更','範囲の要素','a: span<write,usize>','array_span(z)','if (usize(2) < len(a)) { store(element(a, usize(2)), usize(0)); } else { unit };','','let r = g; loan_write(r) { |z| @ }; let v = loan_read(r) { |z| usize(9) / read(element(array_span(z), usize(2))) };'),
('変更','範囲へ写す','a: span<write,usize>, b: span<read,usize>','array_span(z), array_span(y)','if (len(a) == len(b)) { copy_elements(a, b); } else { unit };','','let r = g; let o = Array<usize,4>{usize(0), usize(0), usize(0), usize(0)}; loan_write(r) { |z| loan_read(o) { |y| @ } }; let v = loan_read(r) { |z| usize(9) / read(element(array_span(z), usize(2))) };'),
('変更','入れ替え','a: ref<write,usize>, b: ref<write,usize>','z, y','swap(a, b);','','let r = usize(1); let o = usize(0); loan_write(r) { |z| loan_write(o) { |y| @ } }; '+RT),
('変更','直和の枝','a: ref<write,V>','z','store(a, V::B);','','let r = V::A(usize(1)); loan_write(r) { |z| @ }; let w = match r { A(k) => { usize(1) }, B => { usize(0) }, }; let q = usize(9) / w;'),
('変更','直和の中身','a: ref<write,V>','z','match a { A(k) => { store(k, usize(0)); unit }, B => { unit }, };','','let r = V::A(usize(1)); loan_write(r) { |z| @ }; let q = match r { A(k) => { usize(9) / k }, B => { usize(1) }, };'),
('変更','呼ぶ側の関係','a: ref<write,usize>','z','store(a, n);','','let r = m; if (m <= r) { loan_write(r) { |z| @ }; let q = r - m; unit } else { unit };'),
('変更','ptr の先','p: ptr<Node>, d: ref<read,LifetimeDomain>','p, x','let w = ref_from_ptr(write, p, d); store(w@payload, usize(0));','let w = ref_from_ptr(write, p, d);',node('loan_read(d) { |x| @ }; let v = loan_read(d) { |x| let w = ref_from_ptr(read, p, x); usize(9) / read(w@payload) };')),
('変更','中身を調べない外の関数','a: ref<write,usize>','z','outside(a);','','let r = usize(1); loan_write(r) { |z| @ }; '+RT),
('変更','持ち主を含む構造体の数の欄','a: ref<write,T>','z','store(a@used, usize(0));','',tbox('loan_write(t) { |z| @ }; let q = { let w = t@used; usize(9) / w };')),
('変更','持ち主の要素','a: ref<write,T>','z','if (usize(2) < len(array_span(a@data))) { store(element(array_span(a@data), usize(2)), usize(0)); } else { unit };','',tbox('loan_write(t) { |z| if (usize(2) < len(array_span(z@data))) { store(element(array_span(z@data), usize(2)), usize(1)); @; let q = usize(9) / read(element(array_span(z@data), usize(2))); unit } else { unit } };')),
('借りを切る','直和を替える、中身のref','a: ref<write,V>','z','store(a, V::B);','','let r = V::A(usize(1)); loan_write(r) { |z| match z { A(k) => { @; let q = read(k); unit }, B => { unit }, } };'),
('借りを切る','直和を替えて戻す、中身のref','a: ref<write,V>','z','let o = replace(a, V::B); store(a, o);','','let r = V::A(usize(1)); loan_write(r) { |z| match z { A(k) => { @; let q = read(k); unit }, B => { unit }, } };'),
('配列の入替え','呼ぶ側の範囲','a: ref<write,T>','z',SW%'a@data','',tbox('loan_write(t) { |z| let s = array_span(z@data); @; let l = len(s); let v = if (usize(2) < l) { read(element(s, usize(2))) } else { usize(0) }; };')),
('配列の入替え','長さ','a: ref<write,T>','z',(SW%'a@data').replace('usize(4)','usize(1)'),'',tbox('loan_write(t) { |z| if (usize(2) < len(array_span(z@data))) { @; let v = read(element(array_span(z@data), usize(2))); unit } else { unit } };')),
('配列の入替え','奥の持ち主','a: ref<write,T2>','z','let w = a@t; '+SW%'w@data','',HA%('unit','let t = T2 { t: T { data: hb, used: usize(1) }, k: usize(1) }; loan_write(t) { |z| let o = z@t; let s = array_span(o@data); @; let l = len(s); let v = if (usize(2) < l) { read(element(s, usize(2))) } else { usize(0) }; }; let T2 { t: u, k } = t; let T { data, used } = u; release_heap(data); unit')),
]
E=[(k,n,p,a,e,z,(G if 'g;' in c else '')+c) for k,n,p,a,e,z,c in E]
def names(p): return ', '.join(re.findall(r'(?:^|, )(\w+): ',p))
LOOP='loop (i = usize(0)) { if (i >= n) { break unit; } else { unit }; %s continue(i + usize(1)); };'
def callee(p,e,mode):
    x=names(p); S=lambda f,b: f'fn {f}({p}{X}) -> unit {{ {b} }}\n'
    if mode=='そのまま' or mode=='2回': return S('h',e+' unit')
    if mode=='片方の腕': return S('h',f'if (c) {{ {e} unit }} else {{ unit }}; unit')
    if mode=='途中で戻る': return S('h',f'if (c) {{ {e} return unit; }} else {{ unit }}; unit')
    if mode=='くり返し': return S('h',LOOP%e+' unit')
    if mode=='2段': return S('h0',e+' unit')+S('h',f'h0({x}{Z}); unit')
    if mode=='後の関数の片腕': return S('h0',e+' unit')+S('h1','unit')+S('h',f'if (c) {{ h1({x}{Z}) }} else {{ h0({x}{Z}) }}; unit')
    if mode=='再帰の底': return S('h',f'if (n == usize(0)) {{ {e} unit }} else {{ h({x}, c, n - usize(1)) }}')
    if mode=='相互の再帰': return S('h',f'if (n == usize(0)) {{ unit }} else {{ h2({x}, c, n - usize(1)) }}')+S('h2',f'{e} if (n == usize(0)) {{ unit }} else {{ h({x}, c, n - usize(1)) }}')
MODES=['そのまま','片方の腕','途中で戻る','くり返し','2段','後の関数の片腕','再帰の底','相互の再帰','2回']
def program(it,mode,on):
    k,n,p,a,e,z,c=it; body='{ '+CALL.sub(lambda _:f'h({a}{Z})',c)+' unit };'
    return D+callee(p,e if on else z,mode)+f'fn f(c: bool, n: usize, m: usize) -> unit {{ {body} {body if mode=="2回" else ""} unit }}\nfn main() -> unit {{ unit }}\n'
# 戻った時の関係。例, 仮引数, 戻り値の型, 正しい本体, 間違った本体, 渡す物, 呼ぶ側（@ が呼出し）
R0=[
('結果は引数','x: usize','usize','x','if (c) { x } else { n }','m','if (usize(0) < m) { let r = @; let q = usize(9) / r; unit } else { unit };'),
('結果は引数、片方の出口だけ','x: usize','usize','if (c) { return x; } else { unit }; x','if (c) { return n; } else { unit }; x','m','if (usize(0) < m) { let r = @; let q = usize(9) / r; unit } else { unit };'),
('結果は引数以下','x: usize, y: usize','usize','if (x <= y) { x } else { y }','if (x <= y) { x } else { x }','m, usize(5)','let r = @; let q = usize(5) - r;'),
('結果の範囲','x: usize','usize','if (x < usize(4)) { x } else { usize(3) }','if (x < usize(4)) { x } else { usize(4) }','m','let r = @; let v = loan_read(g) { |z| read(element(array_span(z), r)) };'),
('0でない結果','x: usize','usize','if (x == usize(0)) { usize(1) } else { x }','if (x == usize(1)) { usize(1) } else { x }','m','let r = @; '+RT),
('商','x: usize','usize','x / usize(2)','x','m','let r = @; let q = m - r; let w = r + usize(1);'),
('余り','x: usize','usize','x % usize(4)','x % usize(5)','m','let r = @; let v = loan_read(g) { |z| read(element(array_span(z), r)) };'),
('枝と中身の組','x: usize','V','if (x < usize(4)) { V::A(x) } else { V::B }','if (x < usize(5)) { V::A(x) } else { V::B }','m','let r = match @ { A(k) => { k }, B => { usize(0) }, }; let v = loan_read(g) { |z| read(element(array_span(z), r)) };'),
('来ない枝','x: usize','V','V::A(x)','if (c) { V::A(x) } else { V::B }','m','let w = match @ { A(k) => { usize(1) }, B => { usize(0) }, }; let q = usize(9) / w;'),
('結果の欄を取り違える','x: usize','P','P { i: x % usize(4), j: n }','P { i: n, j: x % usize(4) }','m','let r = @; let v = loan_read(g) { |z| read(element(array_span(z), r@i)) };'),
('入口の値と戻った時の値','a: ref<write,usize>','usize','let o = read(a); o','let o = read(a); store(a, usize(0)); o','z','let y = usize(1); loan_write(y) { |z| if (usize(0) < read(z)) { let r = @; if (usize(0) < r) { let q = usize(9) / read(z); unit } else { unit } } else { unit } };'),
('結果は戻った時の値','a: ref<write,usize>','usize','store(a, n); read(a)','let o = read(a); store(a, n); o','z','let y = m; loan_write(y) { |z| let r = @; if (usize(0) < r) { let q = usize(9) / read(z); unit } else { unit } };'),
('書いた値は引数','a: ref<write,usize>, x: usize','unit','store(a, x); unit','store(a, x); if (c) { store(a, n); unit } else { unit }','z, usize(1)','let y = m; loan_write(y) { |z| @; let q = usize(9) / read(z); unit };'),
('増やした後と入口の値','a: ref<write,usize>','unit','let o = read(a); if (o < usize(9)) { store(a, o + usize(1)); unit } else { unit }','let o = read(a); if (usize(0) < o) { store(a, o - usize(1)); unit } else { unit }','z','let y = usize(1); loan_write(y) { |z| @; let q = usize(9) / read(z); unit };'),
('2つのrefの値の組','a: ref<write,usize>, b: ref<write,usize>','unit','if (c) { store(a, usize(1)); store(b, usize(1)); unit } else { store(a, usize(2)); store(b, usize(2)); unit }','if (c) { store(a, usize(1)); store(b, usize(1)); unit } else { store(a, usize(2)); store(b, usize(0)); unit }','z, y','let u = usize(3); let w = usize(3); loan_write(u) { |z| loan_write(w) { |y| @; let q = usize(9) / read(y); unit } };'),
('返した配列の長さ','x: usize','Option<HeapArray<usize>>','try_heap_array<usize>(usize(4))','try_heap_array<usize>(x)','m','match @ { None => { unit }, Some(hb) => { let v = loan_read(hb) { |z| read(element(array_span(z), usize(2))) }; release_heap(hb); unit }, };'),
]
R0=[(n,p,t,g,b,a,(G if 'read(g)' in c else '')+c) for n,p,t,g,b,a,c in R0]
RM=['そのまま','2段','途中で戻る','再帰','2回']
def rel(it,mode,on):
    n,p,t,g,b,a,c=it; b=b if on else g; x=names(p); S=lambda f,b: f'fn {f}({p}{X}) -> {t} {{ {b} }}\n'
    F={'そのまま':S('h',b),'2回':S('h',b),'2段':S('h0',b)+S('h',f'h0({x}{Z})'),'途中で戻る':S('h0',b)+S('h',f'if (n == usize(7)) {{ return h0({x}{Z}); }} else {{ unit }}; h0({x}{Z})'),'再帰':S('h',f'if (n == usize(7)) {{ {b} }} else {{ if (n == usize(0)) {{ {b} }} else {{ h({x}, c, n - usize(1)) }} }}')}[mode]
    body='{ '+CALL.sub(lambda _:f'h({a}{Z})',c)+' unit };'
    return D+F+f'fn f(c: bool, n: usize, m: usize) -> unit {{ {body} {body if mode=="2回" else ""} unit }}\nfn main() -> unit {{ unit }}\n'
# 前提と重なり。例, 宣言, 良い呼び方, 悪い呼び方。どちらも同じ宣言で、定義は通る
W2='a: ref<write,usize>, b: ref<write,usize>'
H1='let r = usize(5); let o = usize(5); '
PRE=[
('重なると0になる',f'fn h({W2}{X}) -> usize {{ store(a, usize(1)); store(b, usize(0)); usize(9) / read(a) }}',H1+'loan_write(r) { |z| loan_write(o) { |y| let q = h(z, y, c, n); } };',H1+'loan_write(r) { |z| let q = h(z, z, c, n); };'),
('重なると後の値が違う',f'fn h({W2}{X}) -> unit {{ store(a, usize(1)); store(b, usize(0)); unit }}',H1+'loan_write(r) { |z| loan_write(o) { |y| h(z, y, c, n); } }; '+RT,H1+'loan_write(r) { |z| h(z, z, c, n); }; '+RT),
('重なると結果が違う',f'fn h({W2}{X}) -> usize {{ store(a, usize(1)); store(b, usize(0)); read(a) }}',H1+'loan_write(r) { |z| loan_write(o) { |y| let v = h(z, y, c, n); let q = usize(9) / v; } };',H1+'loan_write(r) { |z| let v = h(z, z, c, n); let q = usize(9) / v; };'),
('全体と欄',f'fn h(a: ref<write,P>, b: ref<write,usize>{X}) -> usize {{ store(a@i, usize(1)); store(b, usize(0)); usize(9) / read(a@i) }}','let r = P { i: usize(5), j: usize(5) }; let o = usize(5); loan_write(r) { |z| loan_write(o) { |y| let q = h(z, y, c, n); } };','let r = P { i: usize(5), j: usize(5) }; loan_write(r) { |z| let q = h(z, z@i, c, n); };'),
('同じ要素',f'fn h({W2}{X}) -> usize {{ store(a, usize(1)); store(b, usize(0)); usize(9) / read(a) }}',G+'loan_write(g) { |z| let q = h(element(array_span(z), usize(1)), element(array_span(z), usize(2)), c, n); };',G+'loan_write(g) { |z| let q = h(element(array_span(z), usize(1)), element(array_span(z), n % usize(4)), c, n); };'),
('範囲とその要素',f'fn h(a: ref<write,usize>, s: span<write,usize>{X}) -> usize {{ store(a, usize(1)); if (usize(1) < len(s)) {{ store(element(s, usize(1)), usize(0)); unit }} else {{ unit }}; usize(9) / read(a) }}',G+'let o = usize(1); loan_write(g) { |z| loan_write(o) { |y| let q = h(y, array_span(z), c, n); } };',G+'loan_write(g) { |z| let q = h(element(array_span(z), usize(1)), array_span(z), c, n); };'),
('直和と中身',f'fn h(a: ref<write,V>, b: ref<read,usize>{X}) -> usize {{ store(a, V::B); read(b) }}','let r = V::A(usize(1)); let o = usize(1); loan_write(r) { |z| loan_read(o) { |y| let q = h(z, y, c, n); } };','let r = V::A(usize(1)); loan_write(r) { |z| match z { A(k) => { let q = h(z, k, c, n); unit }, B => { unit }, } };'),
('直和と中身、2段',f'fn h0(a: ref<write,V>, b: ref<read,usize>{X}) -> usize {{ store(a, V::B); read(b) }}\nfn h(a: ref<write,V>, b: ref<read,usize>{X}) -> usize {{ h0(a, b, c, n) }}','let r = V::A(usize(1)); let o = usize(1); loan_write(r) { |z| loan_read(o) { |y| let q = h(z, y, c, n); } };','let r = V::A(usize(1)); loan_write(r) { |z| match z { A(k) => { let q = h(z, k, c, n); unit }, B => { unit }, } };'),
('配列の入替えと、その範囲',f'fn h(a: ref<write,T>, s: span<read,usize>{X}) -> usize {{ {SW%"a@data"} len(s) + (if (usize(0) < len(s)) {{ read(element(s, usize(0))) % usize(2) }} else {{ usize(0) }}) }}'.replace('len(s) + (','').replace('usize(0) })','usize(0) }'),G+tbox('loan_write(t) { |z| loan_read(g) { |y| let q = h(z, array_span(y), c, n); } };'),tbox('loan_write(t) { |z| let q = h(z, array_span(z@data), c, n); };')),
('途中で開いている関数の借り',f'fn h(a: ref<write,T>{X}) -> unit {{ {SW%"a@data"} unit }}\nfn mid(a: ref<write,T>{X}) -> unit {{ h(a, c, n) }}',tbox('loan_write(t) { |z| { let s = array_span(z@data); let l = len(s); }; mid(z, c, n); };'),tbox('loan_write(t) { |z| let s = array_span(z@data); mid(z, c, n); let l = if (usize(0) < len(s)) { read(element(s, usize(0))) } else { usize(0) }; };')),
('失効した ptr',f'fn h(p: ptr<Node>, d: ref<read,LifetimeDomain>{X}) -> usize {{ let w = ref_from_ptr(read, p, d); read(w@payload) }}',node('let v = loan_read(d) { |x| h(p, x, c, n) };'),node('').replace('let f = erase','let v = loan_read(d) { |x| h(p, x, c, n) }; let f = erase')),
('別の Domain',f'fn h(p: ptr<Node>, d: ref<read,LifetimeDomain>{X}) -> usize {{ let w = ref_from_ptr(read, p, d); read(w@payload) }}',node('let e = lifetime_domain(); let v = loan_read(d) { |x| h(p, x, c, n) }; finalize_domain(e);'),node('let e = lifetime_domain(); let v = loan_read(e) { |x| h(p, x, c, n) }; finalize_domain(e);')),
]
def deep(d):  # 同じ約束を、もう1段の関数を通して
    m=re.findall(r'fn h\((.*?)\) -> (\S+) \{',d)[-1]; return re.sub(r'\bh\(','h9(',d)+f'\nfn h({m[0]}) -> {m[1]} {{ h9({names(m[0])}) }}'
def pre(it,mode,on):
    n,d,g,b=it; use={'そのまま':[b if on else g],'2段':[b if on else g],'良い呼び方の後':[g,b if on else g],'悪い呼び方の後に良い物':[b if on else g,g]}[mode]
    return D+(deep(d) if mode=='2段' else d)+'\nfn f(c: bool, n: usize, m: usize) -> unit { '+' '.join('{ '+u+' unit };' for u in use)+' unit }\nfn main() -> unit { unit }\n'
PM=['そのまま','2段','良い呼び方の後','悪い呼び方の後に良い物']
def cases():
    for i in E:
        for m in MODES: yield (i[0],i[1],m),[program(i,m,o) for o in(1,0)]
    for i in R0:
        for m in RM: yield ('関係',i[0],m),[rel(i,m,o) for o in(1,0)]
    for i in PRE:
        for m in PM: yield ('前提と重なり',i[0],m),[pre(i,m,o) for o in(1,0)]
def run(k,t):
    with tempfile.NamedTemporaryFile('w',suffix='.nl') as f:
        f.write(t); f.flush(); q=subprocess.run([k,'--check',f.name],capture_output=True,text=True)
    if not q.returncode: return '受理'
    m=re.search(r'\[([\w-]+)\](.*)',q.stderr); return m[1] if m else '?'+q.stderr[:80].replace('\n',' ')
if __name__=='__main__':
    if sys.argv[1]=='--dump':
        for key,ts in cases():
            d=os.path.join(sys.argv[2],*key); os.makedirs(d,exist_ok=True)
            for w,t in zip(('有','無'),ts): open(f'{d}/{w}.nl','w').write(t)
        sys.exit()
    k=sys.argv[1]; path=os.path.join(os.path.dirname(os.path.abspath(__file__)),'effects.tsv'); old={}
    if '--write' not in sys.argv: old=dict(l.rstrip('\n').split('\t',1) for l in open(path))
    J=list(cases())
    with ThreadPoolExecutor(4) as ex: R=list(ex.map(lambda j:[run(k,t) for t in j[1]],J))
    bad=diff=0; out=[]; power=collections.Counter(); tot=collections.Counter(); weak=[]
    for (key,_),(on,off) in zip(J,R):
        v=f'{on}\t{off}'; s='/'.join(key); out.append(f'{s}\t{v}\n'); tot[key[0]]+=1
        if on=='受理': bad+=1; print('!!! 誤受理',s)
        elif off=='受理': power[key[0]]+=1
        else: weak.append(f'{s} {on} {off}')
        if old and old.get(s)!=v: diff+=1; print('違う',s,old.get(s),'→',v)
    if '--write' in sys.argv: open(path,'w').writelines(out)
    if '-v' in sys.argv:
        w=collections.defaultdict(list)
        for x in weak: a,b,r=x.split(' ')[0].rsplit('/',1)[0],x.split(' ')[0].rsplit('/',1)[1],x; w[a].append((b,x))
        for a,l in w.items(): print(a,len(l),[b for b,_ in l],l[0][1][-90:])
    print(len(J),'組、誤受理',bad,'、固定と違う',diff,'、見つける力がある',{a:f'{power[a]}/{b}' for a,b in tot.items()})
