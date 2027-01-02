"""要約の分類表（CLASSES.md）で、第34回の rows.py に無かった行の例（#2596、第35回、M）。使い方: rows35.py NEWLANGC
出力: 正しい例／誤った例の --check と、本体を開いた理由（--audit-summaries）。"""
import os,sys
exec(open(os.path.dirname(os.path.abspath(__file__))+'/../cycle34_m/rows.py').read().split("row('計算の答え（式を")[0])
src=open(os.path.dirname(os.path.abspath(__file__))+'/../cycle34_m/rows.py').read()
exec(src[src.index("ND='Node {"):src.index("PT='fn f(")])
NODE='struct Node { next: Option<ptr<Node>>, v: u8 }\n'
def two(n,f,good,bad,pre=''):
    a=[run(H+pre+f+'\n'+g+'\n') for g in(good,bad)]
    print('|',n,'|',a[0][0],'|',a[1][0],'|',', '.join(a[0][1]) or '要約だけ','|',', '.join(a[1][1]) or '要約だけ','|')
SS='s: ref<read,LifetimeDomain>'
# 決まらない回数
LOOPW='fn f(p: ptr<Node>, '+SS+') -> unit { loop (q = p) { let w = ref_from_ptr(write, q, s); store(w@v, u8(9)); match read(w@next) { None => { break unit; }, Some(n) => { continue(n); }, } } }'
two('6 くり返しでlinkをたどって書く',LOOPW,world('f(x, s); '+rd('z',250)),world('f(x, s); '+rd('y',250)),NODE)
LOOPR='fn f(p: ptr<Node>, '+SS+') -> u8 { loop (q = p, n = usize(0)) { let w = unchecked ref_from_ptr(read, q, s); if (n < usize(9)) { match read(w@next) { None => { break read(w@v); }, Some(t) => { continue(t, n + usize(1)); }, } } else { break u8(0); } } }'
two('6 uncheckedでたどって読む',LOOPR,world('let k = f(x, s); '+rd('z',250)),world('let k = f(x, s); '+rd('z',253)),NODE)
# 再帰で ptr、持ち主
REC='fn f(p: ptr<Node>, '+SS+') -> unit { let w = ref_from_ptr(write, p, s); store(w@v, u8(9)); match read(w@next) { None => { unit }, Some(n) => { f(n, s) }, } }'
two('21 再帰でptrをたどって書く',REC,world('f(x, s); '+rd('z',250)),world('f(x, s); '+rd('y',250)),NODE)
REO='fn f(b: HeapArray<u8>, n: u8) -> HeapArray<u8> { if (n == u8(0)) { b } else { f(b, n - u8(1)) } }'
RW='match try_heap_array<u8>(usize(2)) { None => { u8(0) }, Some(b) => { let k = f(b, u8(3)); let v = loan_read(k) { |r| read(element(array_span(r), usize(%d))) }; release_heap(k); v }, } }'
two('21 再帰で持ち主を渡す',REO,E+RW%0,E+RW%2)
REK='fn f(n: u8) -> u8 { if (n == u8(0)) { u8(0) } else { let r = f(n - u8(1)); u8(1) } }'
two('21 再帰の結果の範囲（本体から分かる1以下）',REK,E+'f(a) + u8(254) }',E+'f(a) + u8(255) }')
# assert の後の事実
two('27 戻った後の引数の範囲（assert）','fn f(a: u8) -> unit { assert(a < u8(50)); unit }',E+'f(a); a + u8(200) }',E+'f(a); a + u8(210) }')
# 一次式
two('7b 引数に定数を足した結果','fn f(a: u8) -> u8 { if (a < u8(50)) { a + u8(5) } else { u8(0) } }',E+'f(u8(3)) + u8(247) }',E+'f(u8(3)) + u8(248) }')
# raw
RAW='export(c) fn go(a: u8, c: bool) -> u8 { match try_allocate_one<u32>() { None => { u8(0) }, Some(g) => { let OneBacking { allocation: m, raw: r } = g; let v = loan_read(r) { |s| %s }; deallocate(m, r); v }, } }'
two('28 書いたbyteがDefinedになる','fn f(s: ref<read,Storage>) -> unit { storage_write_byte(s, usize(0), byte(u8(5))) }',RAW%'f(s); u8(storage_read_byte(s, usize(0)))',RAW%'f(s); u8(storage_read_byte(s, usize(1)))')
two('28 loopで全部埋める','fn f(s: ref<read,Storage>) -> unit { loop (i = usize(0)) { if (i < usize(4)) { storage_write_byte(s, i, byte(u8(5))); continue(i + usize(1)); } else { break unit; } } }',RAW%'f(s); u8(storage_read_byte(s, usize(3)))',RAW%'u8(storage_read_byte(s, usize(3)))')
# 長さ
BU='struct B { data: HeapArray<u8>, n: u8 }\nfn mk(k: usize, n: u8) -> Option<B> { match try_heap_array<u8>(k) { None => { Option<B>::None }, Some(d) => { Option<B>::Some(B { data: d, n: n }) }, } }\n'
SW_='fn f(b: ref<write,B>, d: HeapArray<u8>) -> HeapArray<u8> { loan_write(b@data) { |w| replace(w, d) } }'
SW_='fn f(b: ref<write,B>, d: HeapArray<u8>) -> HeapArray<u8> { replace(b@data, d) }'
HW=E+'match try_heap_array<u8>(usize(2)) { None => { u8(0) }, Some(d0) => { match try_heap_array<u8>(usize(8)) { None => { release_heap(d0); u8(0) }, Some(d1) => { let b = B { data: %s, n: u8(0) }; let o = loan_write(b) { |w| f(w, %s) }; release_heap(o); let v = loan_read(b) { |r| read(element(array_span(r@data), usize(7))) }; let B { data, n } = b; release_heap(data); v }, } }, } }'
two('29 置いた配列の長さ',SW_,HW%('d0','d1'),HW%('d1','d0'),'struct B { data: HeapArray<u8>, n: u8 }\n')
# ptr の権利
two('19b 結果のptrは読むだけ','fn f(p: ptr<Node>, '+SS+') -> ptr<Node> { let r = ref_from_ptr(read, p, s); ptr_from_ref(r) }',world('let k = f(x, s); let w = ref_from_ptr(read, k, s); read(w@v)'),world('let k = f(x, s); let w = ref_from_ptr(write, k, s); store(w@v, u8(9)); u8(0)'),NODE)
# Allocation と raw の対応
DEL='fn f(m: Allocation, r: Storage) -> unit { deallocate(m, r) }'
T2_='export(c) fn go(a: u8, c: bool) -> u8 { match try_allocate_one<u8>() { None => { u8(0) }, Some(g) => { match try_allocate_one<u8>() { None => { let OneBacking { allocation: m, raw: r } = g; deallocate(m, r); u8(0) }, Some(h) => { let OneBacking { allocation: m1, raw: r1 } = g; let OneBacking { allocation: m2, raw: r2 } = h; f(m1, %s); f(m2, %s); u8(1) }, } }, } }'
two('26 Allocationと範囲の対応',DEL,T2_%('r1','r2'),T2_%('r2','r1'))
# 条件と生存
OW_=open(os.path.dirname(os.path.abspath(__file__))+'/../cycle34_m/forms.py').read().split("PRE='''")[1].split("'''")[0].replace('sum T { X, Y }','sum H { E, F(O), }')
MAY='fn f(o: O, c: bool) -> H { if (c) { let e = fin(o); H::E } else { H::F(o) } }'
MB=E+'match try_allocate_one<Node>() { None => { u8(0) }, Some(g) => { let k = mk(g, u8(1)); let O { at, mem, life } = k; let old = at; match f(O { at: at, mem: mem, life: life }, c) { %s } }, } }'
KP='let O { at, mem, life } = k2; %slet z = fin(O { at: at, mem: mem, life: life }); '
RO='let v = loan_read(life) { |s| let r = ref_from_ptr(read, old, s); read(r@v) }; '
two('14d 結果の変種と、持ち主が有るか',MAY,MB%('E => { u8(0) }, F(k2) => { '+KP%''+'z },'),MB%('E => { u8(0) }, F(k2) => { u8(1) },'),OW_)
two('14d 変種ごとに、前のptrが使えるか',MAY,MB%('E => { u8(0) }, F(k2) => { '+KP%RO+'v },'),MB%('E => { let l = lifetime_domain(); let v = loan_read(l) { |s| let r = ref_from_ptr(read, old, s); read(r@v) }; finalize_domain(l); v }, F(k2) => { '+KP%''+'z },'),OW_)
two('1b 持ち主を選び、選ばない方を終える','fn f(a: O, b: O, c: bool) -> O { if (c) { let e = fin(b); a } else { let e = fin(a); b } }',*[E+'match try_allocate_one<Node>() { None => { u8(0) }, Some(g) => { let k1 = mk(g, u8(1)); match try_allocate_one<Node>() { None => { fin(k1) }, Some(h) => { let k2 = mk(h, u8(2)); let k = f(k1, k2, c); '+t+' }, } }, } }' for t in('fin(k)','let z = fin(k); fin(k1)')],OW_)
two2=lambda b:E+'match try_allocate_one<Node>() { None => { u8(0) }, Some(g) => { let k = mk(g, u8(1)); '+b+' }, } }'
OPN='let O { at, mem, life } = %s; '
READ='let v = loan_read(life) { |s| let r = ref_from_ptr(read, old, s); read(r@v) }; '
BK_='O { at: at, mem: mem, life: life }'
D8='match try_allocate_one<Node>() { None => { let w = fin(O { at: at, mem: mem, life: life }); w }, Some(g2) => { let n2 = mk(g2, u8(2)); let h = H::F(O { at: at, mem: mem, life: life }); let o = loan_write(h) { |w| f(w, n2) }; let z = match h { E => { u8(0) }, F(q) => { fin(q) }, }; match o { E => { u8(0) }, F(k2) => { '
two('8 取り出した持ち主は、入口に有った物',"fn f(s: ref<write,H>, x: O) -> H { replace(s, H::F(x)) }",two2(OPN%'k'+'let old = at; '+D8+'let O { at: a3, mem: m3, life: l3 } = k2; let v = loan_read(l3) { |s| let r = ref_from_ptr(read, old, s); read(r@v) }; let y = fin(O { at: a3, mem: m3, life: l3 }); v }, } }, }'),two2(OPN%'k'+'let old = at; '+D8+'u8(1) }, } }, }'),OW_)
REN='fn f(o: O, a: u8) -> O { if (a < u8(50)) { o } else { let O { at, mem, life } = o; let e = loan_exclusive_read(life) { |z| destroy(at, z) }; let n = loan_read(life) { |s| initialize(e, Node { next: Option<ptr<Node>>::None, v: u8(7) }, s) }; O { at: n, mem: mem, life: life } } }'
CAL=lambda x,u:two2(OPN%'k'+'let old = at; let k2 = f('+BK_+', '+x+'); let O { at: at2, mem: mem2, life: life2 } = k2; '+READ.replace('old',u).replace('life','life2')+'let y = fin(O { at: at2, mem: mem2, life: life2 }); v')
two('14c 数の条件で作り直す。定数で呼び、前のptrを使う',REN,CAL('u8(3)','old'),CAL('u8(60)','old'),OW_)
two('14c 同じ。結果のptrを使う',REN,CAL('a','at2'),CAL('a','old'),OW_)
REB=REN.replace('a: u8','a: bool').replace('a < u8(50)','a')
two('14c boolで作り直す。trueで呼び、前のptrを使う',REB,CAL('true','old'),CAL('false','old'),OW_)
# 範囲の一部の重なり
OV='fn f(w: span<write,u8>, r: span<read,u8>) -> unit { if (usize(0) < len(w)) { if (usize(0) < len(r)) { store(element(w, usize(0)), read(element(r, usize(0)))) } else { unit } } else { unit } }'
OC='export(c) fn go(a: u8, c: bool) -> u8 { let v = Array<u8,4>{u8(1),u8(2),u8(3),u8(4)}; loan_write(v) { |w| let s = array_span(w); f(subspan(s, usize(0), usize(3)), subspan(s, usize(1), usize(%d))); read(element(s, usize(%d))) } }'
two('13 範囲の一部が重なる',OV,OC%(3,3),OC%(3,4))
# 引数4個
FOUR='fn f(a: ref<write,u8>, b: ref<write,u8>, c: ref<write,u8>, d: ref<read,u8>) -> u8 { store(a, u8(9)); store(b, u8(8)); store(c, u8(7)); read(d) }'
FC=E+'let v = u8(1); let u = u8(3); loan_write(v) { |w| loan_write(u) { |x| f(w, w, x, x) } } + u8(%d) }'
two('13 引数4個、2組が同じ場所',FOUR,FC%248,FC%249)
# 「出口ごとの場合」の語だけを本体にした版（hb は知らない選択、h は知らない値）
HZ='unchecked extern(c) fn hz() -> usize;\n'
U='fn use_it(a: usize, b: usize, c: bool) -> usize { if (a > usize(50) || b > usize(60)) { return usize(0); } else { }; usize(%d) - pick(a, b, c) }\nfn main() -> unit { let g = use_it(usize(9), usize(4), false); unit }'
two('32 出口ごとの上限（a以下、b以下）','fn pick(a: usize, b: usize, c: bool) -> usize { if (hb()) { return a; } else { }; if (hb()) { return b; } else { }; let d = hz(); assert(d <= a); d }',U%60,U%59,HZ)
V='fn f(x: usize) -> usize { if (x < usize(8)) { let v2 = step2(x); usize(%d) - v2 } else { usize(4) } }\nfn main() -> unit { let m = f(usize(7)); unit }'
two('7-2 出口ごとの差（a-1、又は0）','fn step2(a: usize) -> usize { if (hb()) { assert(a > usize(0)); a - usize(1) } else { assert(a == usize(0)); a } }',V%6,V%5)
FW4='fn f(a: ref<write,u8>, b: ref<write,u8>, c: ref<write,u8>, d: ref<read,u8>) -> u8 { store(a, h()); store(b, h()); store(c, h()); h() }'
F4=E+'let v = u8(1); let u = u8(3); let o = loan_write(v) { |w| loan_write(u) { |x| f(w, w, x, x) } }; %s }'
two('13-2 重なりを決めない版と、後の確かめ',FW4,F4%'if (o <= u8(7)) { o + u8(248) } else { u8(0) }',F4%'o + u8(248)')
