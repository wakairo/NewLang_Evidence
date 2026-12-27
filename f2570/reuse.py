# 検査の答えの使い回し（#2567 のイ）で取り違える反例。同じ関数を、1つだけ違う呼び方で2回呼ぶ。
#   python3 reuse.py newlangc [--write]      --write で、mainの答えを reuse.tsv に固定する。普段はそれと比べる
# 各項目: 名前, 宣言, 良い呼び方, 悪い呼び方。1本ずつ、良良、良悪、悪良、別の関数から、2段はさんだ形、を作る。
# 正しい答え: 良だけなら受理。悪が1つでもあれば、悪だけの時と同じ符号で、同じ行（ファイルの中の、断った式の場所）を指して断る。
import sys,re,subprocess,os,tempfile
A8='let g = Array<u8,8>{u8(0), u8(1), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0)};'
NODE='struct Node { next: Option<ptr<Node>>, payload: u8 }\n'
def nd(body,v=7): return f'match try_allocate_one<Node>() {{ None => {{ unit }}, Some(w1) => {{ let OneBacking {{ allocation: a, raw }} = w1; let s = into_slot<Node>(raw); let d = lifetime_domain(); let p = loan_read(d) {{ |x| initialize(s, Node {{ next: Option<ptr<Node>>::None, payload: u8({v}) }}, x) }}; {body} unit }} }}'
FIN='let k = loan_exclusive_read(d) { |x| destroy(p, x) }; let f = erase_slot<Node>(k); finalize_domain(d); deallocate(a, f);'
IX=' let v = loan_read(g) { |z| read(element(array_span(z), r)) };'   # r を長さ8の配列の添字に使う
ID='fn h(i: usize) -> usize { i }'
DUO='match try_allocate_one<Node>() { None => { unit }, Some(w1) => { let OneBacking { allocation: a1, raw: raw1 } = w1; match try_allocate_one<Node>() { None => { deallocate(a1, raw1); unit }, Some(w2) => { let OneBacking { allocation: a2, raw: raw2 } = w2; let s1 = into_slot<Node>(raw1); let s2 = into_slot<Node>(raw2); let d1 = lifetime_domain(); let d2 = lifetime_domain(); let p1 = loan_read(d1) { |x| initialize(s1, Node { next: Option<ptr<Node>>::None, payload: u8(1) }, x) }; let p2 = loan_read(d2) { |x| initialize(s2, Node { next: Option<ptr<Node>>::None, payload: u8(2) }, x) }; @ unit }, } }, };'
LEASE=NODE+'struct Lease { p: ptr<Node>, a: Allocation, d: LifetimeDomain }\nfn h(l: Lease) -> unit { let Lease { p, a, d } = l; let k = loan_exclusive_read(d) { |x| destroy(p, x) }; let f = erase_slot<Node>(k); finalize_domain(d); deallocate(a, f); unit }'
RD=NODE+'fn h(p: ptr<Node>, d: ref<read,LifetimeDomain>) -> u8 { let r = ref_from_ptr(read, p, d); read(r@payload) }'
WR='fn h(a: ref<write,u8>, b: ref<write,u8>) -> usize { store(b, u8(1)); store(a, u8(9)); usize(read(b)) }'
E1=lambda i,d:f'let k{i} = loan_exclusive_read({d}) {{ |x| destroy(p{i}, x) }}; let f{i} = erase_slot<Node>(k{i});'
DEND=E1(1,'d1')+E1(2,'d2')+' finalize_domain(d1); finalize_domain(d2); deallocate(a1, f1); deallocate(a2, f2);'
# 節3つ。p1 と p2 は寿命 d、p3 は寿命 e。q は {p1,p2}、p は {p1,p2,p3}
def T3(i,d,v,rest,fail): return f'match try_allocate_one<Node>() {{ None => {{ {fail} unit }}, Some(w{i}) => {{ let OneBacking {{ allocation: a{i}, raw: raw{i} }} = w{i}; let s{i} = into_slot<Node>(raw{i}); let p{i} = loan_read({d}) {{ |x| initialize(s{i}, Node {{ next: Option<ptr<Node>>::None, payload: u8({v}) }}, x) }}; {rest} }}, }};'
FR=lambda i,d:E1(i,d)+f' deallocate(a{i}, f{i});'
FD=' finalize_domain(d); finalize_domain(e);'
TRI='let d = lifetime_domain(); let e = lifetime_domain(); '+T3(1,'d',7,T3(2,'d',5,T3(3,'e',0,'let q = if (n < usize(1)) { p1 } else { p2 }; let p = if (n < usize(3)) { q } else { p3 }; @ '+FR(1,'d')+FR(2,'d')+FR(3,'e')+FD+' unit',FR(1,'d')+FR(2,'d')+FD)+' unit',FR(1,'d')+FD)+' unit',FD)
L=[
# 出口の値の事実。本体は引数が何でも通るので、取り違えは戻り値の事実に出る
('値',ID,A8+' let r = h(usize(3));'+IX,A8+' let r = h(usize(9));'+IX),
('値の範囲',ID,A8+' let r = h(n % usize(8));'+IX,A8+' let r = h(n % usize(9));'+IX),
('除いた値',ID,'if (n != usize(0)) { let r = h(n); let q = usize(9) / r; unit } else { unit };','if (n != usize(1)) { let r = h(n); let q = usize(9) / r; unit } else { unit };'),
('由来の違う同じ型の値',ID,'let r = h(n); let q = n - r;','let r = h(m); let q = n - r;'),
('引数どうしの関係','fn h(i: usize, j: usize) -> usize { if (i <= j) { i } else { j } }','let r = h(n, m); let q = n - r;','let r = h(m, usize(5)); let q = n - r;'),
('呼ぶ側だけが知る関係',ID,'if (m <= n) { let r = h(m); let q = n - r; unit } else { unit };','if (n <= m) { let r = h(m); let q = n - r; unit } else { unit };'),
('長さとの関係',ID,A8+' let v = loan_read(g) { |z| let s = subspan(array_span(z), usize(0), n % usize(9)); if (m < len(s)) { let r = h(m); read(element(s, r)) } else { u8(0) } };',A8+' let v = loan_read(g) { |z| let s = subspan(array_span(z), usize(0), n % usize(9)); if (m < usize(8)) { let r = h(m); read(element(s, r)) } else { u8(0) } };'),
# 範囲の長さは、呼んだ関数の戻り値から呼ぶ側へ伝わらない（span_formal）ので、取り違えは起きない
('参照の先の値','fn h(r: ref<read,usize>) -> usize { read(r) }',A8+' let c = usize(3); let r = loan_read(c) { |z| h(z) };'+IX,A8+' let c = usize(9); let r = loan_read(c) { |z| h(z) };'+IX),
('呼ぶ順番（間の書込み）','fn h(r: ref<read,usize>) -> usize { read(r) }',A8+' let c = usize(3); let r0 = loan_read(c) { |z| h(z) }; let r = loan_read(c) { |z| h(z) };'+IX,A8+' let c = usize(3); let r0 = loan_read(c) { |z| h(z) }; let o = loan_write(c) { |z| replace(z, usize(9)) }; let r = loan_read(c) { |z| h(z) };'+IX),
('直和の枝','fn h(o: Option<usize>) -> usize { match o { None => { usize(9) }, Some(v) => { v }, } }',A8+' let r = h(Option<usize>::Some(usize(3)));'+IX,A8+' let r = h(Option<usize>::None);'+IX),
('直和の中身','fn h(o: Option<usize>) -> usize { match o { None => { usize(9) }, Some(v) => { v }, } }',A8+' let r = h(Option<usize>::Some(usize(3)));'+IX,A8+' let r = h(Option<usize>::Some(usize(9)));'+IX),
('積の欄','struct P { i: usize, j: usize }\nfn h(p: P) -> usize { p@j }',A8+' let r = h(P { i: usize(9), j: usize(3) });'+IX,A8+' let r = h(P { i: usize(3), j: usize(9) });'+IX),
('経路',ID,'if (usize(1) <= n) { let r = h(n); let q = r - usize(1); unit } else { unit };','if (usize(1) <= n) { unit } else { let r = h(n); let q = r - usize(1); unit };'),
('くり返しの一周目と二周目',ID,'let e = loop (i = usize(3)) { let r = h(i); if (usize(0) < r) { continue(r - usize(1)); } else { break r; } };','let e = loop (i = usize(3)) { let r = h(i); if (n < usize(9)) { continue(r - usize(1)); } else { break r; } };'),
('HeapArrayの長さ','fn h(b: HeapArray<u8>) -> usize { let r = loan_read(b) { |z| len(array_span(z)) }; release_heap(b); r }','match try_heap_array<u8>(usize(4)) { None => { unit }, Some(b) => { '+A8+' let r = h(b);'+IX+' unit }, };','match try_heap_array<u8>(usize(9)) { None => { unit }, Some(b) => { '+A8+' let r = h(b);'+IX+' unit }, };'),
# 重なりと、書いた先
('重なり',WR,A8+' let c = u8(1); let e = u8(1); let r = loan_write(c) { |x| loan_write(e) { |y| h(x, y) } };'+IX,A8+' let c = u8(1); let r = loan_write(c) { |x| h(x, x) };'+IX),
('重なりの向き','fn h(a: ref<write,u8>, b: ref<write,u8>, c: ref<write,u8>) -> usize { store(a, u8(1)); store(b, u8(9)); usize(read(a)) + usize(read(c)) }',A8+' let q = u8(1); let e = u8(1); let r = loan_write(q) { |x| loan_write(e) { |y| h(x, y, x) } };'+IX,A8+' let q = u8(1); let e = u8(1); let r = loan_write(q) { |x| loan_write(e) { |y| h(x, y, y) } };'+IX),
('要素の重なり',WR,A8+' let r = loan_write(g) { |z| let s = array_span(z); h(element(s, usize(2)), element(s, usize(3))) };'+IX,A8+' let r = loan_write(g) { |z| let s = array_span(z); h(element(s, usize(3)), element(s, usize(3))) };'+IX),
('どの要素か分からない重なり',WR,A8+' let r = loan_write(g) { |z| let s = array_span(z); h(element(s, usize(2)), element(s, usize(3))) };'+IX,A8+' let r = loan_write(g) { |z| let s = array_span(z); h(element(s, n % usize(8)), element(s, usize(3))) };'+IX),
('要素と範囲の重なり','fn h(a: ref<write,u8>, s: span<read,u8>) -> usize { if (usize(0) < len(s)) { store(a, u8(1)); usize(read(element(s, usize(0)))) } else { usize(0) } }',None,None),
('書いた先','fn h(a: ref<write,usize>) -> unit { store(a, usize(9)) }',A8+' let r = usize(1); let e = usize(1); loan_write(e) { |z| h(z) };'+IX,A8+' let r = usize(1); let e = usize(1); loan_write(r) { |z| h(z) };'+IX),
('書いた値','fn h(a: ref<write,usize>, v: usize) -> unit { store(a, v) }',A8+' let r = usize(1); loan_write(r) { |z| h(z, usize(3)) };'+IX,A8+' let r = usize(1); loan_write(r) { |z| h(z, usize(9)) };'+IX),
('書いた先（同じ型の欄）','struct P { i: usize, j: usize }\nfn h(a: ref<write,usize>) -> unit { store(a, usize(9)) }',A8+' let p = P { i: usize(1), j: usize(1) }; loan_write(p) { |z| h(z@i) }; let r = p@j;'+IX,A8+' let p = P { i: usize(1), j: usize(1) }; loan_write(p) { |z| h(z@j) }; let r = p@j;'+IX),
# 引数に無い、生きたref
('引数に無い生きたref','fn h(a: ref<write,Option<u8>>) -> unit { store(a, Option<u8>::None) }','let o = Option<u8>::Some(u8(3)); loan_write(o) { |z| h(z) };','let o = Option<u8>::Some(u8(3)); loan_write(o) { |z| match z { None => { unit }, Some(v) => { h(z); let q = read(v); unit }, } };'),
('引数どうしの、直和とその中身','fn h(a: ref<write,Option<u8>>, b: ref<read,u8>) -> u8 { store(a, Option<u8>::None); read(b) }','let o = Option<u8>::Some(u8(3)); let c = u8(1); let q = loan_write(o) { |z| loan_read(c) { |w| h(z, w) } };','let o = Option<u8>::Some(u8(3)); let q = loan_write(o) { |z| match z { None => { u8(0) }, Some(v) => { h(z, v) }, } };'),
# ptr、寿命、持ち主
('失効したptr',RD,nd('let r = loan_read(d) { |x| h(p, x) }; '+FIN)+';',nd('let k = loan_exclusive_read(d) { |x| destroy(p, x) }; let r = loan_read(d) { |x| h(p, x) }; let f = erase_slot<Node>(k); finalize_domain(d); deallocate(a, f);')+';'),
('作り直した節の古いptr',RD,nd('let r = loan_read(d) { |x| h(p, x) }; '+FIN)+';',nd('let k = loan_exclusive_read(d) { |x| destroy(p, x) }; let p2 = loan_read(d) { |x| initialize(k, Node { next: Option<ptr<Node>>::None, payload: u8(1) }, x) }; let r = loan_read(d) { |x| h(p, x) }; let k2 = loan_exclusive_read(d) { |x| destroy(p2, x) }; let f = erase_slot<Node>(k2); finalize_domain(d); deallocate(a, f);')+';'),
('別の寿命',RD,nd('let r = loan_read(d) { |x| h(p, x) }; '+FIN)+';',nd('let e = lifetime_domain(); let r = loan_read(e) { |x| h(p, x) }; finalize_domain(e); '+FIN)+';'),
('節の値',RD,nd(A8+' let r = usize(loan_read(d) { |x| h(p, x) });'+IX+FIN)+';',nd(A8+' let r = usize(loan_read(d) { |x| h(p, x) });'+IX+FIN,9)+';'),
('持ち主の組',LEASE,DUO.replace('@','h(Lease { p: p1, a: a1, d: d1 }); h(Lease { p: p2, a: a2, d: d2 });'),DUO.replace('@','h(Lease { p: p1, a: a2, d: d1 }); h(Lease { p: p2, a: a1, d: d2 });')),
('寿命の組',LEASE,DUO.replace('@','h(Lease { p: p1, a: a1, d: d1 }); h(Lease { p: p2, a: a2, d: d2 });'),DUO.replace('@','h(Lease { p: p1, a: a1, d: d2 }); h(Lease { p: p2, a: a2, d: d1 });')),
('終わらせた先のptr',LEASE,DUO.replace('@','h(Lease { p: p1, a: a1, d: d1 }); let q = loan_read(d2) { |x| let r = ref_from_ptr(read, p2, x); read(r@payload) }; h(Lease { p: p2, a: a2, d: d2 });'),DUO.replace('@','h(Lease { p: p1, a: a1, d: d1 }); let q = loan_read(d2) { |x| let r = ref_from_ptr(read, p1, x); read(r@payload) }; h(Lease { p: p2, a: a2, d: d2 });')),
('約束の有無',NODE+'fn h(r: ref<read,Node>) -> u8 { read(r@payload) }',DUO.replace('@','let p = if (n < usize(2)) { p1 } else { p2 }; let x = loan_read(d1) { |s| let r = ref_from_ptr(read, p1, s); h(r) }; let q = u8(10) / x; '+DEND),DUO.replace('@','let p = if (n < usize(2)) { p1 } else { p2 }; let x = loan_read(d1) { |s| let r = unchecked ref_from_ptr(read, p, s); h(r) }; let q = u8(10) / x; '+DEND)),
('約束が1回目だけの時の候補の一覧',NODE+'fn h(r: ref<read,Node>) -> u8 { read(r@payload) }',TRI.replace('@','let x = loan_read(d) { |s| let r1 = ref_from_ptr(read, q, s); let r = ref_from_ptr(read, q, s); h(r) }; let v = u8(10) / x;'),TRI.replace('@','let x = loan_read(d) { |s| let r1 = ref_from_ptr(read, q, s); let r = unchecked ref_from_ptr(read, p, s); h(r) }; let v = u8(10) / x;')),
('終わらせた後の名前','fn h(b: HeapArray<u8>) -> unit { release_heap(b) }','match try_heap_array<u8>(usize(4)) { None => { unit }, Some(b) => { h(b) }, };','match try_heap_array<u8>(usize(4)) { None => { unit }, Some(b) => { h(b); let r = loan_read(b) { |z| len(array_span(z)) }; unit }, };'),
]
def build(D,seq,mode):
    bs=['{ '+x+' unit };' for x in seq]
    N='n: usize, m: usize'
    if mode=='同じ関数': return D+f'\nfn t({N}) -> unit {{\n'+'\n'.join(bs)+'\nunit }\nfn main() -> unit { unit }\n'
    if mode=='別の関数': return D+'\n'+'\n'.join(f'fn t{i}({N}) -> unit {{\n{b}\nunit }}' for i,b in enumerate(bs))+'\nfn main() -> unit { unit }\n'
    D2=re.sub(r'\bh\b','h0',D); m=re.search(r'fn h0\((.*?)\) -> (\S+(?: \S+)?) \{',D2); ps=re.findall(r'(\w+): ',m[1]); D2+=f'\nfn h({m[1]}) -> {m[2]} {{ h0({", ".join(ps)}) }}'
    return D2+f'\nfn t({N}) -> unit {{\n'+'\n'.join(bs)+'\nunit }\nfn main() -> unit { unit }\n'
def run(k,t):
    with tempfile.NamedTemporaryFile('w',suffix='.nl') as f:
        f.write(t); f.flush(); q=subprocess.run([k,'--check',f.name],capture_output=True,text=True)
    if not q.returncode: return '受理',''
    m=re.search(r':(\d+):(\d+)-[\d:]+: \w+(?:\(\w+\))?\[([\w-]+)\]',q.stderr); return (m[3],t.split('\n')[int(m[1])-1]) if m else ('?'+q.stderr[:60],'')
if __name__=='__main__':
    k=sys.argv[1]; path=os.path.join(os.path.dirname(os.path.abspath(__file__)),'reuse.tsv'); old={}
    if '--write' not in sys.argv: old=dict(l.rstrip('\n').split('\t',1) for l in open(path))
    out=[]; bad=0
    for n,D,g,b in L:
        if not g or not b: continue
        for mode in('同じ関数','別の関数','2段'):
            r={q:run(k,build(D,[g if c=='良' else b for c in q],mode)) for q in('良','悪','良良','良悪','悪良','悪悪','良悪良')}
            why=[]
            if r['良'][0]!='受理' or r['良良'][0]!='受理': why.append(f"良が通らない {r['良'][0]}/{r['良良'][0]}")
            if r['悪'][0]=='受理': why.append('悪が通る')
            for q in('良悪','悪良','悪悪','良悪良'):
                if r[q]!=r['悪']: why.append(f"{q}が違う {r[q][0]}")
            key=f'{n}/{mode}'; val=r['悪'][0]
            if old and old.get(key)!=val: why.append(f'固定した答え {old.get(key)}')
            out.append(f'{key}\t{val}\n'); bad+=bool(why)
            if why: print('!!!',key,val,why)
    if '--write' in sys.argv: open(path,'w').writelines(out)
    print(len(out),'組、食い違い',bad)
