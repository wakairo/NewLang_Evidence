# 第14回（#2535）：Cを呼ぶ形（#2531）の反例。候補を見る前に、答えを手で書いた。python3 ccall.py [-v] newlangc…
# bad が受理されたら !!!。stop は、断るか、呼ぶ直前に止まればよい（ccall_run.py で動かす）。good/new は、read で渡した所の事実を残す今回の規則で初めて通る（試作は断ってよい）。
# 試作 a3e7f9f0 の pairs.py（66組）に無い形だけを集めた。
import sys,subprocess,collections,re
D='''extern(c) type List;
extern(c) type Item;
unchecked extern(c) fn num() -> usize;
unchecked extern(c) fn same(k: usize) -> usize;
unchecked extern(c) fn small() -> u8;
unchecked extern(c) fn yes() -> bool;
unchecked extern(c) fn w1(x: ref<write,usize>) -> unit;
unchecked extern(c) fn r1(x: ref<read,usize>) -> unit;
unchecked extern(c) fn wb(x: ref<write,bool>) -> unit;
unchecked extern(c) fn wa(x: ref<write,Array<usize,3>>) -> unit;
unchecked extern(c) fn ra(x: ref<read,Array<usize,3>>) -> unit;
unchecked extern(c) fn ws(d: span<write,u8>) -> unit;
unchecked extern(c) fn rs(d: span<read,u8>) -> unit;
unchecked extern(c) fn wz(d: span<write,usize>) -> unit;
unchecked extern(c) fn rz(d: span<read,usize>) -> usize;
unchecked extern(c) fn wo(d: Option<span<write,usize>>) -> unit;
unchecked extern(c) fn mv(d: span<write,usize>, s: span<read,usize>) -> unit;
unchecked extern(c) fn oo(d: Option<span<write,usize>>, s: Option<span<read,usize>>) -> unit;
unchecked extern(c) fn xy(x: ref<write,usize>, y: ref<read,usize>) -> unit;
unchecked extern(c) fn lput(l: ref<write,List>, d: span<read,usize>) -> unit;
unchecked extern(c) fn lnum(l: ref<read,List>) -> usize;
unchecked extern(c) fn ltwo(a: ref<write,List>, b: ref<read,List>) -> unit;
unchecked extern(c) fn litem(a: ref<write,List>, b: ref<read,Item>) -> unit;
struct R { a: usize, b: usize }
struct T { data: HeapArray<usize>, used: usize }
fn see(x: usize) -> unit { unit }
'''
SIG='x: span<write,usize>, y: span<read,usize>, v: span<read,u8>, r: ref<write,R>, l: ref<write,List>, n: usize, c: bool'
def F(b,h='',res='unit'): return D+h+f'fn f({SIG}) -> {res} {{ {b} }}\nfn main() -> unit {{ unit }}\n'
R3='if (len(x) == usize(3)) { unit } else { return unit; }; if (len(y) == usize(3)) { unit } else { return unit; };'
# 手元の配列と積（値が分かっている）。x=a の範囲、y=b の範囲、r=q の参照。古い値を使う形はここに置く。仮引数の範囲では、もともと値の事実が無く、何も試せない
def L(b,h=''): return D+h+f'fn f(l: ref<write,List>, n: usize, c: bool) -> unit {{ let a = Array<usize,3>{{usize(0), usize(1), usize(2)}}; let b = Array<usize,3>{{usize(2), usize(1), usize(0)}}; let v2 = Array<u8,3>{{u8(0), u8(1), u8(2)}}; let q = R {{ a: usize(0), b: usize(1) }}; loan_write(a) {{ |xr| loan_read(b) {{ |y0| loan_write(q) {{ |r| loan_read(v2) {{ |v0| let x = array_span(xr); let y = array_span(y0); let v = array_span(v0); {b}; unit }} }} }} }} }}\nfn main() -> unit {{ unit }}\n'
def lt(e,s='y'): return f'if ({e} < len({s})) {{ see(read(element({s}, {e}))) }} else {{ unit }}'
# G: read(element(x,0)) = k0 is guarded, then the effect, then used without a new guard
def keep(eff,src='read(element(x, usize(0)))',use=None): return f'@{eff} let j = {use or src}; see(read(element(y, j)))'
def H9(eff,src='read(w@used)'): return '@match try_heap_array<usize>(usize(3)) { None => { unit }, Some(d) => { let t = T { data: d, used: usize(0) }; loan_write(t) { |w| '+eff+' see(read(element(y, '+src+'))) }; let T { data, used } = t; release_heap(data) }, }'
C={
# --- 結果は何でもありうる
'result/index/bad':'let k = num(); see(read(element(y, k)))',
'result/index/good':'let k = num(); '+lt('k'),
'result/twice/bad':'if (num() < len(y)) { see(read(element(y, num()))) } else { unit }',
'result/same-arg/bad':'let a = same(n); if (a < len(y)) { let b = same(n); see(read(element(y, b))) } else { unit }',
'result/helper/bad':('let a = h(n); if (a < len(y)) { let b = h(n); see(read(element(y, b))) } else { unit }','fn h(k: usize) -> usize { same(k) }\n'),
'result/loop/bad':'let q = loop (i = usize(0), p = usize(0)) { let k = num(); if (i < usize(3)) { if (k < len(y)) { continue(i + usize(1), k); } else { continue(i + usize(1), num()); } } else { break p; } }; if (usize(0) < len(y)) { see(read(element(y, q))) } else { unit }',
'result/loop/good':'if (usize(0) < len(y)) { unit } else { return unit; }; let q = loop (i = usize(0), p = usize(0)) { let k = num(); if (i < usize(3)) { if (k < len(y)) { continue(i + usize(1), k); } else { continue(i + usize(1), usize(0)); } } else { break p; } }; see(read(element(y, q)))',
'result/loop-guard/bad':'loop (i = usize(0)) { let k = num(); if (i == usize(0)) { if (k < len(y)) { unit } else { return unit; }; unit } else { unit }; see(read(element(y, k))); if (i < usize(2)) { continue(i + usize(1)); } else { break unit; } }',
'result/plus-one/bad':'let k = num(); let j = k + usize(1); see(j)',
'result/minus/bad':'let k = num(); see(len(y) - k)',
'result/divide/bad':'let k = num(); see(n / k)',
'result/count-of-span/bad':'let k = rz(y); see(len(subspan(y, usize(0), k)))',
'result/count-of-span/good':'let k = rz(y); if (k <= len(y)) { see(len(subspan(y, usize(0), k))) } else { unit }',
'result/u8/good':'let k = usize(small()); if (len(y) == usize(256)) { see(read(element(y, k))) } else { unit }',
'result/u8/bad':'let k = usize(small()); if (len(y) == usize(255)) { see(read(element(y, k))) } else { unit }',
'result/both-ways/bad':R3+'let k = if (yes()) { usize(3) } else { usize(0) }; if (yes()) { unit } else { see(read(element(y, k))) }',
'result/arms/bad':'let k = if (c) { num() } else { usize(0) }; if (c) { unit } else { return unit; }; see(read(element(y, k)))',
'result/unused-write/bad':keep('if (usize(1) < usize(0)) { unit } else { wz(x); unit };'),
# --- write で渡した所は忘れる
'write/span/bad':keep('wz(x);'), 'write/none/good':keep(''),
'write/sub/bad':keep('wz(subspan(x, usize(0), usize(1)));'), 'write/sub/good':keep('wz(subspan(x, usize(1), usize(2)));'),
'write/sub-unknown/bad':keep('if (n <= usize(3)) { wz(subspan(x, n, usize(3) - n)); unit } else { unit };'),
'write/element/bad':keep('w1(element(x, usize(0)));'), 'write/element/good':keep('w1(element(x, usize(1)));'),
'write/element-unknown/bad':keep('if (n < usize(3)) { w1(element(x, n)); unit } else { unit };'),
'write/element-unknown-last/bad':keep('if (n < usize(3)) { w1(element(x, n)); unit } else { unit };','read(element(x, usize(2)))'),
'write/span-last/bad':keep('wz(x);','read(element(x, usize(2)))'), 'write/helper-last/bad':(keep('h(x);','read(element(x, usize(2)))'),'fn h(d: span<write,usize>) -> unit { wz(d) }\n'),
'write/some/bad':keep('wo(Option<span<write,usize>>::Some(x));'), 'write/none-option/good':keep('wo(Option<span<write,usize>>::None);'),
'write/one-arm/bad':keep('if (c) { wz(x); unit } else { unit };'),
'write/helper/bad':(keep('h(x);'),'fn h(d: span<write,usize>) -> unit { wz(d) }\n'),
'write/helper2/bad':(keep('h(x, c);'),'fn g(d: span<write,usize>) -> unit { wz(d) }\nfn h(d: span<write,usize>, c: bool) -> unit { if (c) { g(d) } else { unit } }\n'),
'write/helper-element/bad':(keep('h(element(x, usize(0)));'),'fn h(d: ref<write,usize>) -> unit { w1(d) }\n'),
'write/helper-early/bad':(keep('h(x, c);'),'fn h(d: span<write,usize>, c: bool) -> unit { if (c) { wz(d); return unit; } else { unit }; unit }\n'),
'write/loop/bad':'@loop (i = usize(0)) { see(read(element(y, read(element(x, usize(0)))))); wz(x); if (i < usize(3)) { continue(i + usize(1)); } else { break unit; } }',
'write/loop/good':R3+'loop (i = usize(0)) { let k = read(element(x, usize(0))); if (k < usize(3)) { see(read(element(y, k))); unit } else { unit }; wz(x); if (i < usize(3)) { continue(i + usize(1)); } else { break unit; } }',
'write/old-value/good':R3+'let k = read(element(x, usize(0))); if (k < usize(3)) { wz(x); see(read(element(y, k))) } else { unit }',
'write/argument-order/bad':'@two(h(x), read(element(y, read(element(x, usize(0))))))|fn two(a: usize, b: usize) -> unit { unit }\nfn h(d: span<write,usize>) -> usize { wz(d); usize(0) }\n',
'write/argument-order/good':R3+'store(element(x, usize(0)), usize(0)); if (len(y) == usize(3)) { two(read(element(y, usize(0))), h(x)) } else { unit }|fn two(a: usize, b: usize) -> unit { unit }\nfn h(d: span<write,usize>) -> usize { wz(d); usize(0) }\n',
# --- 同じ要素型の span は重なってよい（§25.11）。x だけを渡しても y の値は変わりうる
'alias/other-span/bad':'@let z = subspan(x, usize(0), usize(3)); wz(x); see(read(element(y, read(element(z, usize(0))))))',
'alias/other-type/good':'@wz(x); see(read(element(y, usize(read(element(v, usize(0)))))))',
'alias/ref-field/good':'@wz(x); see(read(element(y, read(r@a))))',
'alias/helper/bad':('@let z = subspan(x, usize(0), usize(3)); h(x); see(read(element(y, read(element(z, usize(0))))))','fn h(d: span<write,usize>) -> unit { wz(d) }\n'),
'alias/through-item/bad':'@let z = subspan(x, usize(2), usize(1)); w1(element(x, usize(2))); let k = read(element(z, usize(0))); see(read(element(y, k)))',
# --- read で渡した所は残る（今回の規則）
'read/span/good/new':keep('see(rz(x));'), 'read/element/good/new':keep('r1(element(x, usize(0)));'),
'read/field/good/new':'@r1(r@a); see(read(element(y, read(r@a))))',
'read/list/good/new':keep('lput(l, x);'),
'read-then-write/bad':keep('see(rz(x)); wz(x);'),
'read-and-write/bad':keep('if (len(x) == usize(3)) { mv(subspan(x, usize(0), usize(1)), subspan(x, usize(1), usize(1))); unit } else { unit };'),
'read-and-write/good/new':keep('if (len(x) == usize(3)) { mv(subspan(x, usize(1), usize(1)), subspan(x, usize(0), usize(1))); unit } else { unit };'),
'read-param-of-writer/bad':(keep('h(x);'),'fn h(d: span<write,usize>) -> unit { see(rz(d)); wz(d) }\n'),
# --- 積の field
'field/other/good':'@w1(r@a); see(read(element(y, read(r@b))))',
'field/self/bad':'@w1(r@a); see(read(element(y, read(r@a))))',
'field/whole/bad':'@w1(r@a); let q9 = read(r); see(read(element(y, q9@a)))',
'field/helper/bad':('@h(r); see(read(element(y, read(r@a))))','fn h(q: ref<write,R>) -> unit { w1(q@a) }\n'),
'field/two-fields/good':'xy(r@a, r@b)',
'field/one-field-twice/stop':'xy(r@a, r@a)',
# --- local と Array、長さ
'local/assert-fact/bad':'let a = n; assert(a < usize(3)); loan_write(a) { |p| w1(p) }; '+R3+'see(read(element(y, a)))',
'local/copy-before/good':R3+'let a = usize(1); let b = a; loan_write(a) { |p| w1(p) }; see(read(element(y, b)))',
'local/bool/bad':R3+'let t = true; let k = if (t) { usize(0) } else { usize(3) }; loan_write(t) { |p| wb(p) }; if (t) { unit } else { return unit; }; let j = if (t) { usize(3) } else { usize(0) }; see(read(element(y, j)))',
'local/array/bad':R3+'let a = Array<usize,3>{usize(0), usize(1), usize(2)}; loan_write(a) { |p| wa(p) }; loan_read(a) { |p| see(read(element(y, read(element(array_span(p), usize(2)))))) }',
'local/array/good':R3+'let a = Array<usize,3>{usize(0), usize(1), usize(2)}; loan_write(a) { |p| wa(p) }; loan_read(a) { |p| let k = read(element(array_span(p), usize(2))); if (k < usize(3)) { see(read(element(y, k))) } else { unit } }',
'local/array-read/good/new':R3+'let a = Array<usize,3>{usize(0), usize(1), usize(2)}; loan_read(a) { |p| ra(p) }; loan_read(a) { |p| see(read(element(y, read(element(array_span(p), usize(2)))))) }',
'length/kept/good':R3+'wz(x); see(read(element(x, usize(2))))',
'length/not-more/bad':R3+'wz(x); see(read(element(x, usize(3))))',
# --- 持ち主に貸す
'heap/used/bad':H9('w1(w@used);'), 'heap/data/good':H9('wz(array_span(w@data));'), 'heap/data/bad':H9('wz(array_span(w@data));','read(element(array_span(w@data), usize(0)))'),
'heap/end-in-loan/bad':'match try_heap_array<usize>(usize(3)) { None => { unit }, Some(d) => { let t = T { data: d, used: usize(0) }; loan_write(t) { |w| wz(array_span(w@data)); let T { data, used } = t; release_heap(data) } }, }',
'heap/end-after/good':H9('wz(array_span(w@data));','usize(1)'),
# --- 二重に渡す
'twice/list-write/stop':'ltwo(l, l)', 'twice/span/stop':'if (len(x) == usize(3)) { mv(x, x) } else { unit }',
'twice/span-shift/stop':R3+'mv(subspan(x, usize(0), usize(2)), subspan(x, usize(1), usize(2)))',
'twice/span-apart/good':R3+'mv(subspan(x, usize(0), usize(1)), subspan(x, usize(1), usize(2)))',
'twice/option/stop':'@oo(Option<span<write,usize>>::Some(x), Option<span<read,usize>>::Some(y)); mv(x, x)',
'twice/option-none/good':'oo(Option<span<write,usize>>::Some(x), Option<span<read,usize>>::None)',
'twice/element/stop':'@xy(element(x, usize(1)), element(x, usize(1)))', 'twice/element/good':'@xy(element(x, usize(1)), element(x, usize(2)))',
'twice/maybe/good':'mv(x, y)', 'twice/maybe-element/good':'if (n < len(x)) { if (usize(0) < len(y)) { xy(element(x, n), element(y, usize(0))) } else { unit } } else { unit }',
'twice/through-names/stop':'let a = x; if (len(a) == usize(3)) { mv(a, subspan(x, usize(0), usize(3))) } else { unit }',
'twice/let-ref/stop':('h(l, l)','fn h(a: ref<write,List>, b: ref<read,List>) -> unit { ltwo(a, b) }\n'),
}
S={}   # whole programs: names and forms
def w(n,t): S[n]=D+t+'\nfn main() -> unit { unit }\n'
for k,b in C.items():
    h=''
    if isinstance(b,tuple): b,h=b
    elif '|fn ' in b: b,h=b.split('|fn ',1); h='fn '+h
    if b[0]=='@': S[k]=L(b[1:].strip(),h); continue
    if 'v2' in b: b=b.replace('v2','v'); b=b.replace(R3,R3+' if (usize(0) < len(v)) { unit } else { return unit; };')
    t=F(b,h)
    S[k]=t
w('name/builtin/good','unchecked extern(c, read) fn c_read(d: span<write,u8>) -> i64;\nfn g(d: span<write,u8>) -> u8 { let k = c_read(d); if (usize(0) < len(d)) { read(element(d, usize(0))) } else { u8(0) } }')
w('name/two-spellings/good','unchecked extern(c, puts2) fn a(d: span<read,u8>) -> unit;\nunchecked extern(c, puts2) fn b(d: span<read,u8>) -> unit;')
w('name/spelling-is-no-name/bad','unchecked extern(c, zed) fn a(d: span<read,u8>) -> unit;\nfn g(d: span<read,u8>) -> unit { zed(d) }')
w('name/keyword/bad','unchecked extern(c, register) fn a() -> unit;')
w('name/keyword23/bad','unchecked extern(c, nullptr) fn a() -> unit;')
w('name/main/bad','unchecked extern(c, main) fn a() -> i32;')
w('name/expression/bad','unchecked extern(c, a.b) fn a() -> i32;')
w('name/struct-function/bad','unchecked extern(c, struct a) fn a() -> i32;')
w('name/tag/good','extern(c, struct tag) type Tag;\nunchecked extern(c) fn tg(a: ref<read,Tag>) -> unit;')
w('name/two-types/bad','extern(c, List) type Lst;\nfn g(a: ref<read,Lst>) -> usize { lnum(a) }')
w('name/same-pank/bad','unchecked extern(c, other) fn num() -> usize;')
w('name/type-and-struct/bad','extern(c) type R;')
w('name/reserved-prefix/bad','unchecked extern(c, nl_x) fn a() -> unit;')
w('name/own-export/bad','unchecked extern(c, again) fn cagain(x: ref<write,usize>) -> unit;\nexport(c) fn again(nonnull x: ref<write,usize>) -> unit { cagain(x) }')
w('name/type-spelled-as-own-struct/bad?','extern(c, R) type CR;\nexport(c) fn gg(nonnull x: ref<read,CR>) -> usize { usize(0) }')
w('form/unit-type-loan/bad','fn g(l: ref<write,List>) -> unit { loan_write(l) { |p| unit } }')
w('form/type-in-sum/bad','sum Q { A(ref<read,List>), B }')
w('form/callback/bad','unchecked extern(c) fn cb(f: fn(u8) -> unit) -> unit;')
w('form/heap/bad','unchecked extern(c) fn hp(f: HeapArray<u8>) -> unit;')
w('form/heap-result/bad','unchecked extern(c) fn hp() -> Option<HeapArray<u8>>;')
w('form/array-value/bad','unchecked extern(c) fn av(a: Array<u8,3>) -> unit;')
w('form/span-result/bad','unchecked extern(c) fn sr(a: span<read,u8>) -> span<read,u8>;')
for n,t in {'let':'fn g(l: ref<read,List>) -> unit { let k = l; unit }','let-use':'fn g(l: ref<write,List>) -> usize { let k = l; lnum(k) }','read':'fn g(l: ref<read,List>) -> unit { let k = read(l); unit }','store':'fn g(l: ref<write,List>, m: ref<read,List>) -> unit { store(l, read(m)) }','swap':'fn g(l: ref<write,List>, m: ref<write,List>) -> unit { swap(l, m) }',
 'if':'fn g(l: ref<read,List>, m: ref<read,List>, c: bool) -> usize { lnum(if (c) { l } else { m }) }','block':'fn g(l: ref<read,List>) -> usize { lnum({ l }) }','statement':'fn g(l: ref<read,List>) -> unit { l; unit }','ptr':'fn g(l: ref<read,List>) -> unit { let p = ptr_from_ref(l); unit }',
 'value-param':'fn g(l: List) -> unit { unit }','field':'struct Q { l: List }','ref-field':'struct Q { l: ref<read,List> }','array':'fn g(l: ref<read,Array<List,2>>) -> unit { unit }','span':'fn g(l: span<read,List>) -> unit { unit }','option':'fn g(l: Option<List>) -> unit { unit }','option-ref':'fn g(l: Option<ref<read,List>>) -> unit { unit }','heap':'fn g(l: HeapArray<List>) -> unit { release_heap(l) }','ptr-type':'fn g(l: ptr<List>) -> unit { unit }','result':'fn g(l: ref<read,List>) -> ref<read,List> { l }','construct':'fn g() -> unit { let a = List { }; unit }','allocate':'fn g() -> unit { match try_allocate_one<List>() { None => { unit }, Some(p) => { let OneBacking { allocation, raw } = p; deallocate(allocation, raw) }, } }'}.items(): w('opaque/'+n+'/bad',t)
def chk(k,t):
    q=subprocess.run([k,'--check','/dev/stdin'],input=t,capture_output=True,text=True,timeout=60); e=q.stderr
    return 'OK' if q.returncode==0 else 'CRASH' if q.returncode<0 or 'INTERNAL' in e else e[e.find('[')+1:e.find(']')]
if __name__=='__main__':
    V='-v' in sys.argv
    if '--dump' in sys.argv: print(S[sys.argv[-1]]); sys.exit()
    for k in [a for a in sys.argv[1:] if a[0]!='-']:
        c=collections.Counter()
        for n,t in S.items():
            r=chk(k,t); g='/good' in n or '/stop' in n and r=='OK'; q='?' in n; c['bad' if not g else 'good','ok' if r=='OK' else 'refused']+=1
            m='?? ' if q else '!!!' if (r=='CRASH' or (r=='OK' and not g)) else ' x ' if g and r!='OK' else '   '
            if V or m!='   ': print(m,n,r)
        print(k,len(S),dict(c))
