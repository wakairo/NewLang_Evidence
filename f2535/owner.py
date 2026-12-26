# 第14回（#2535）：持ち主を運ぶ直和と Option（#2533）の反例。候補を見る前に、答えを手で書いた。
#   python3 owner.py [-v] newlangc…     危険なのに受理（!!!）、正しいのに拒否（ x ）
#   python3 owner.py --run newlangc     受理した正しい例を、確保の失敗を1つずつ入れて ASan/LSan で動かす
#   python3 owner.py --dump 名前
# nested（直和の中の直和）は §26.26a が今回選ばないので、ok を断ってもよい。
# bad の後の語は誤りの種類：leak（片付け忘れ）twice（二重の解放）after（渡した後の使用）lent（貸出中の消費）len（長さの取違え）
import sys,subprocess,collections,tempfile,os,re
D='''struct Buf { data: HeapArray<u8>, used: usize }
struct Pair { p: HeapArray<u8>, q: HeapArray<u8> }
sum Put { Done, Full(HeapArray<u8>) }
sum Two { A(HeapArray<u8>), B(HeapArray<u8>), C }
sum Num { Some1(HeapArray<u8>), Code(u8) }
sum Bufs { One(Buf), Both(Pair), Zero }
sum Outer { In(Put), Out(u8) }
fn see(x: u8) -> unit { unit }
fn drop(b: HeapArray<u8>) -> unit { release_heap(b) }
fn endput(s: Put) -> unit { match s { Done => { unit }, Full(b) => { release_heap(b) }, } }
fn endtwo(s: Two) -> unit { match s { A(b) => { release_heap(b) }, B(b) => { release_heap(b) }, C => { unit }, } }
fn endnum(s: Num) -> unit { match s { Some1(b) => { release_heap(b) }, Code(k) => { see(k) }, } }
fn endpair(s: Pair) -> unit { let Pair { p, q } = s; release_heap(p); release_heap(q) }
fn endbufs(s: Bufs) -> unit { match s { One(t) => { let Buf { data, used } = t; release_heap(data) }, Both(t) => { endpair(t) }, Zero => { unit }, } }
fn endouter(s: Outer) -> unit { match s { In(t) => { endput(t) }, Out(k) => { see(k) }, } }
fn put(b: HeapArray<u8>, ok: bool) -> Put { if (ok) { release_heap(b); Put::Done } else { Put::Full(b) } }
fn idput(s: Put) -> Put { s }
fn make(n: usize, ok: bool) -> Num { if (ok) { match try_heap_array<u8>(n) { None => { Num::Code(u8(1)) }, Some(b) => { Num::Some1(b) }, } } else { Num::Code(u8(2)) } }
'''
A=lambda v='a',n='n':f' let {v} = match try_heap_array<u8>({n}) {{ None => {{ return unit; }}, Some(z{v}) => {{ z{v} }}, }};'
A2=A('a','n')+' let b = match try_heap_array<u8>(m) { None => { release_heap(a); return unit; }, Some(zb) => { zb }, };'
E1='match s { Done => { unit }, Full(x) => { release_heap(x) }, }'
def at(x,i): return f'loan_read({x}) {{ |r| let t = array_span(r); if ({i} < len(t)) {{ see(read(element(t, {i}))) }} else {{ unit }} }};'
def raw(x,i): return f'loan_read({x}) {{ |r| see(read(element(array_span(r), {i}))) }};'
C={
# 4つの契約（いつも消費、成功した時だけ消費、新しい資源、借りるだけ）
'always/ok':A()+' drop(a)','always/bad/after':A()+' drop(a); drop(a)','always/bad/leak':A()+' unit',
'onsuccess/ok':A()+' match put(a, c) { Done => { unit }, Full(x) => { release_heap(x) }, }',
'onsuccess/ok2':A()+' let s = put(a, c); '+E1,
'onsuccess/bad/after':A()+' match put(a, c) { Done => { unit }, Full(x) => { release_heap(a) }, }',
'onsuccess/bad/twice':A()+' match put(a, c) { Done => { unit }, Full(x) => { release_heap(x); release_heap(x) }, }',
'onsuccess/bad/leak':A()+' match put(a, c) { Done => { unit }, Full(x) => { unit }, }',
'onsuccess/bad/leak2':A()+' match put(a, c) { Done => { unit }, Full(_) => { unit }, }',
'onsuccess/bad/leak3':A()+' let s = put(a, c); unit','onsuccess/bad/leak4':A()+' put(a, c); unit',
'onsuccess/retry/ok':A()+' match put(a, c) { Done => { unit }, Full(x) => { match put(x, true) { Done => { unit }, Full(y) => { release_heap(y) }, } }, }',
'onsuccess/retry/bad/leak':A()+' match put(a, c) { Done => { unit }, Full(x) => { match put(x, true) { Done => { unit }, Full(y) => { unit }, } }, }',
'fresh/ok':' match make(n, c) { Some1(x) => { release_heap(x) }, Code(k) => { see(k) }, }',
'fresh/bad/leak':' match make(n, c) { Some1(x) => { unit }, Code(k) => { see(k) }, }',
'borrow/ok':A()+' let s = Put::Full(a); match s { Done => { unit }, Full(x) => { '+at('x','i')+' release_heap(x) }, }',
# 構築は持ち主を渡す
'build/bad/after':A()+' let s = Put::Full(a); release_heap(a); endput(s)','build/bad/after2':A()+' let s = Put::Full(a); let t = Put::Full(a); endput(s); endput(t)',
'build/pair/bad/after':A()+' let s = Bufs::Both(Pair { p: a, q: a }); endbufs(s)',
'build/pair/ok':A2+' let s = Bufs::Both(Pair { p: a, q: b }); endbufs(s)',
'build/unused/bad/leak':A()+' Put::Full(a); unit',
# 中身の無い腕でも、型としては捨てられない（§26.4）
'empty/ok':' let s = Put::Done; endput(s)','empty/bad/leak':' let s = Put::Done; unit','empty/bad/leak2':' Put::Done; unit',
# 変数の経由、渡し直し
'move/ok':A()+' let s = Put::Full(a); let t = s; let u = idput(t); endput(u)','move/bad/after':A()+' let s = Put::Full(a); let t = s; endput(t); endput(s)',
'move/bad/after2':A()+' let s = Put::Full(a); endput(idput(s)); endput(s)','move/bad/leak':A()+' let s = Put::Full(a); let t = idput(s); unit',
'move/args/bad/after':A()+' let s = Put::Full(a); h(s, s)|fn h(p: Put, q: Put) -> unit { endput(p); endput(q) }\n',
'match-twice/bad/after':A()+' let s = Put::Full(a); '+E1+'; '+E1,
'match-then-pass/bad/after':A()+' let s = Put::Full(a); match s { Done => { unit }, Full(x) => { release_heap(x); endput(s) }, }',
# 腕ごとの責務と合流
'arms/both-kinds/ok':A()+' let s = if (c) { Two::A(a) } else { Two::B(a) }; endtwo(s)',
'arms/one-left/bad/leak':A2+' let s = if (c) { Two::A(a) } else { Two::B(b) }; endtwo(s)',
'arms/one-left/ok':A2+' let s = if (c) { release_heap(b); Two::A(a) } else { release_heap(a); Two::B(b) }; endtwo(s)',
'arms/empty-keeps/bad/leak':A()+' let s = if (c) { Two::A(a) } else { Two::C }; endtwo(s)',
'arms/empty-keeps/bad/twice':A()+' let s = if (c) { Two::A(a) } else { Two::C }; endtwo(s); release_heap(a)',
'arms/empty/ok':A()+' let s = if (c) { Two::A(a) } else { release_heap(a); Two::C }; endtwo(s)',
'arms/correlated/bad/leak':A()+' let s = if (c) { Put::Full(a) } else { Put::Done }; '+E1+'; if (c) { unit } else { release_heap(a) }',
'arms/outer/bad/twice':A2+' let s = Two::A(a); match s { A(x) => { release_heap(x); release_heap(b) }, B(x) => { release_heap(x) }, C => { unit }, }; release_heap(b)',
'arms/outer/bad/leak':A2+' let s = Two::A(a); match s { A(x) => { release_heap(x); release_heap(b) }, B(x) => { release_heap(x) }, C => { release_heap(b) }, }',
'arms/outer/ok':A2+' let s = if (c) { Two::A(a) } else { Two::B(a) }; match s { A(x) => { release_heap(x); release_heap(b) }, B(x) => { release_heap(x); release_heap(b) }, C => { release_heap(b) }, }',
'arms/value/ok':A2+' let s = if (c) { Two::A(a) } else { Two::B(a) }; let y = match s { A(x) => { release_heap(b); x }, B(x) => { release_heap(x); b }, C => { b }, }; release_heap(y)',
'arms/value/bad/leak':A2+' let s = if (c) { Two::A(a) } else { Two::B(a) }; let y = match s { A(x) => { x }, B(x) => { release_heap(x); b }, C => { b }, }; release_heap(y)',
'arms/value/bad/twice':A2+' let s = if (c) { Two::A(a) } else { Two::B(a) }; let y = match s { A(x) => { release_heap(b); x }, B(x) => { release_heap(x); b }, C => { b }, }; release_heap(y); release_heap(b)',
'arms/rebuild/ok':A()+' let s = Two::A(a); let t = match s { A(x) => { Two::B(x) }, B(x) => { Two::A(x) }, C => { Two::C }, }; endtwo(t)',
'arms/rebuild/bad/leak':A()+' let s = Two::A(a); let t = match s { A(x) => { Two::B(x) }, B(x) => { Two::C }, C => { Two::C }, }; endtwo(t)',
'arms/never-taken/bad/leak':A()+' let s = Two::A(a); match s { A(x) => { release_heap(x) }, B(x) => { unit }, C => { unit }, }',
# 早い return
'return/ok':A()+' let s = put(a, c); let x = match s { Done => { return unit; }, Full(y) => { y }, }; release_heap(x)',
'return/bad/leak':A2+' let s = put(a, c); let x = match s { Done => { return unit; }, Full(y) => { y }, }; release_heap(x); release_heap(b)',
'return/ok2':A2+' let s = put(a, c); let x = match s { Done => { release_heap(b); return unit; }, Full(y) => { y }, }; release_heap(x); release_heap(b)',
'return/payload/bad/leak':A()+' let s = put(a, c); match s { Done => { unit }, Full(y) => { if (d) { return unit; } else { unit }; release_heap(y) }, }',
'return/whole/bad/leak':A()+' let s = put(a, c); if (d) { return unit; } else { unit }; endput(s)',
'return/whole/ok':A()+' let s = put(a, c); if (d) { endput(s); return unit; } else { unit }; endput(s)',
'return/argument/bad/leak':A()+' h(Put::Full(a), if (d) { return unit; } else { usize(1) })|fn h(p: Put, k: usize) -> unit { endput(p) }\n',
'return/argument/ok':A()+' h(if (d) { release_heap(a); return unit; } else { usize(1) }, Put::Full(a))|fn h(k: usize, p: Put) -> unit { endput(p) }\n',
'return/field/bad/leak':A()+' let s = Bufs::One(Buf { data: a, used: if (d) { return unit; } else { usize(1) } }); endbufs(s)',
'return/field2/bad/leak':A2+' let s = Bufs::Both(Pair { p: a, q: if (d) { release_heap(b); return unit; } else { b } }); endbufs(s)',
'return/scrutinee/bad/leak':A2+' match put(a, if (d) { return unit; } else { c }) { Done => { unit }, Full(y) => { release_heap(y) }, }; release_heap(b)',
'return/result/ok':' endput(h(n, c))|fn h(n: usize, c: bool) -> Put { match try_heap_array<u8>(n) { None => { return Put::Done; }, Some(b) => { if (c) { return Put::Full(b); } else { unit }; release_heap(b); Put::Done }, } }\n',
'return/result/bad/leak':' endput(h(n, c))|fn h(n: usize, c: bool) -> Put { match try_heap_array<u8>(n) { None => { return Put::Done; }, Some(b) => { if (c) { return Put::Done; } else { unit }; Put::Full(b) }, } }\n',
'return/result/bad/twice':' endput(h(n, c))|fn h(n: usize, c: bool) -> Put { match try_heap_array<u8>(n) { None => { return Put::Done; }, Some(b) => { release_heap(b); if (c) { return Put::Full(b); } else { unit }; Put::Done }, } }\n',
# くり返し：外の持ち主を中で終える、中の持ち主を残して抜ける
'loop/outer/bad/twice':A()+' let s = Put::Full(a); loop (k = usize(0)) { endput(s); if (k < i) { continue(k + usize(1)); } else { break unit; } }',
'loop/inner/ok':' loop (k = usize(0)) { let s = make(n, c); endnum(s); if (k < i) { continue(k + usize(1)); } else { break unit; } }',
'loop/inner/bad/leak':' loop (k = usize(0)) { let s = make(n, c); if (k < i) { endnum(s); continue(k + usize(1)); } else { break unit; } }',
'loop/inner/bad/leak2':' loop (k = usize(0)) { let s = make(n, c); if (k < i) { continue(k + usize(1)); } else { endnum(s); break unit; } }',
'loop/arm-break/bad/leak':' loop (k = usize(0)) { match make(n, c) { Some1(x) => { if (d) { break unit; } else { unit }; release_heap(x) }, Code(e) => { see(e) }, }; if (k < i) { continue(k + usize(1)); } else { break unit; } }',
'loop/end-and-break/ok':A()+' let s = Put::Full(a); loop (k = usize(0)) { if (k < i) { continue(k + usize(1)); } else { endput(s); break unit; } }',
'loop/some-breaks/bad/leak':A()+' let s = Put::Full(a); loop (k = usize(0)) { if (d) { break unit; } else { unit }; if (k < i) { continue(k + usize(1)); } else { endput(s); break unit; } }',
# 直和の中の直和、積の中の持ち主
'nested/ok':A()+' let s = Outer::In(put(a, c)); match s { In(t) => { match t { Done => { unit }, Full(x) => { release_heap(x) }, } }, Out(k) => { see(k) }, }',
'nested/bad/leak':A()+' let s = Outer::In(put(a, c)); match s { In(t) => { unit }, Out(k) => { see(k) }, }',
'nested/bad/leak2':A()+' let s = Outer::In(put(a, c)); match s { In(_) => { unit }, Out(k) => { see(k) }, }',
'nested/bad/leak3':A()+' let s = Outer::In(put(a, c)); match s { In(t) => { match t { Done => { unit }, Full(_) => { unit }, } }, Out(k) => { see(k) }, }',
'nested/bad/twice':A()+' let s = Outer::In(put(a, c)); match s { In(t) => { endput(t); endput(t) }, Out(k) => { see(k) }, }',
'nested/empty/bad/leak':' let s = Outer::Out(u8(1)); unit',
'pair/bad/leak':A2+' let s = Bufs::Both(Pair { p: a, q: b }); match s { One(t) => { let Buf { data, used } = t; release_heap(data) }, Both(t) => { let Pair { p, q } = t; release_heap(p) }, Zero => { unit }, }',
'pair/bad/twice':A2+' let s = Bufs::Both(Pair { p: a, q: b }); match s { One(t) => { let Buf { data, used } = t; release_heap(data) }, Both(t) => { let Pair { p, q } = t; release_heap(p); release_heap(p); release_heap(q) }, Zero => { unit }, }',
'pair/split/ok':A2+' let s = Bufs::Both(Pair { p: a, q: b }); match s { One(t) => { let Buf { data, used } = t; release_heap(data) }, Both(t) => { let Pair { p, q } = t; let u = Two::B(p); release_heap(q); endtwo(u) }, Zero => { unit }, }',
'option/ok':A()+' let s = Option<HeapArray<u8>>::Some(a); match s { None => { unit }, Some(x) => { release_heap(x) }, }',
'option/bad/leak':A()+' let s = Option<HeapArray<u8>>::Some(a); match s { None => { unit }, Some(x) => { unit }, }',
'option/product/ok':A()+' let s = Option<Buf>::Some(Buf { data: a, used: n }); match s { None => { unit }, Some(t) => { let Buf { data, used } = t; release_heap(data) }, }',
'option/product/bad/leak':A()+' let s = Option<Buf>::Some(Buf { data: a, used: n }); match s { None => { unit }, Some(t) => { let u = t; unit }, }',
'option/product/bad/leak2':A()+' let s = Option<Buf>::Some(Buf { data: a, used: n }); match s { None => { unit }, Some(t) => { let Buf { data, used } = t; unit }, }',
'option/to-sum/ok':' let s = match try_heap_array<u8>(n) { None => { Put::Done }, Some(x) => { Put::Full(x) }, }; endput(s)',
# 貸している間に消費・置換しない
'lent/payload/bad/lent':A()+' let s = Put::Full(a); match s { Done => { unit }, Full(x) => { loan_read(x) { |r| release_heap(x) } }, }',
'lent/whole/bad/lent':A()+' let s = Put::Full(a); loan_read(s) { |r| endput(s) }',
'lent/buf/bad/lent':A()+' let s = Bufs::One(Buf { data: a, used: n }); match s { One(t) => { loan_write(t) { |r| let y = array_span(r@data); endbufs(Bufs::One(t)) } }, Both(t) => { endpair(t) }, Zero => { unit }, }',
'store/bad/leak':A()+' let s = Put::Full(a); loan_write(s) { |r| store(r, Put::Done) }; endput(s)',
'replace/bad/leak':A()+' let s = Put::Full(a); loan_write(s) { |r| let o = replace(r, Put::Done); unit }; endput(s)',
'borrowed-match/bad/twice':A()+' let s = Put::Full(a); loan_read(s) { |r| match r { Done => { unit }, Full(x) => { release_heap(x) }, } }; endput(s)',
# 長さと値の事実は、選ばれた持ち主に付く
'len/arm/ok':' let a = match try_heap_array<u8>(usize(4)) { None => { return unit; }, Some(z) => { z }, }; let s = Two::A(a); match s { A(x) => { '+at('x','i')+' release_heap(x) }, B(x) => { release_heap(x) }, C => { unit }, }',
'len/joined/bad/len':A2+' let s = if (c) { release_heap(b); Two::A(a) } else { release_heap(a); Two::A(b) }; match s { A(x) => { if (i < n) { '+raw('x','i')+' unit } else { unit }; release_heap(x) }, B(x) => { release_heap(x) }, C => { unit }, }',
'len/other-arm/bad/len':A2+' let s = if (c) { release_heap(b); Two::A(a) } else { release_heap(a); Two::B(b) }; match s { A(x) => { release_heap(x) }, B(x) => { if (i < n) { '+raw('x','i')+' unit } else { unit }; release_heap(x) }, C => { unit }, }',
'len/helper/bad/len':A()+' match make(m, true) { Some1(x) => { if (i < n) { '+raw('x','i')+' unit } else { unit }; release_heap(x) }, Code(k) => { see(k) }, }; release_heap(a)',
'len/swapped/bad/len':A2+' let s = Bufs::Both(Pair { p: b, q: a }); match s { One(t) => { endbufs(Bufs::One(t)) }, Both(t) => { let Pair { p, q } = t; if (i < n) { '+raw('p','i')+' unit } else { unit }; release_heap(p); release_heap(q) }, Zero => { unit }, }',
'len/none/bad/len':' match make(n, c) { Some1(x) => { '+raw('x','usize(0)')+' release_heap(x) }, Code(k) => { see(k) }, }',
'used-not-len/bad/len':A()+' let s = Bufs::One(Buf { data: a, used: m }); match s { One(t) => { let Buf { data, used } = t; if (i < used) { '+raw('data','i')+' unit } else { unit }; release_heap(data) }, Both(t) => { endpair(t) }, Zero => { unit }, }',
}
# 関数の定義だけで誤り（呼ばれない）
W={
'def/param/bad/leak':'fn g(s: Put) -> unit { unit }','def/param/bad/leak2':'fn g(s: Two) -> unit { match s { A(x) => { release_heap(x) }, B(x) => { unit }, C => { unit }, } }',
'def/param/bad/twice':'fn g(s: Put) -> Put { match s { Done => { Put::Done }, Full(x) => { release_heap(x); Put::Full(x) }, } }',
'def/param/ok':'fn g(s: Put, t: Put) -> Put { endput(t); s }','def/two/bad/leak':'fn g(s: Put, t: Put) -> Put { s }',
'def/array/bad/leak':'fn g(s: Array<Put,2>) -> unit { unit }',
'def/exhaustive/bad/leak':'fn g(s: Two) -> unit { match s { A(x) => { release_heap(x) }, C => { unit }, } }',
}
RUN=['usize(3), usize(1), usize(2), %s, %s'%(c,d) for c in('true','false') for d in('true','false')]+['usize(0), usize(0), usize(0), true, false']
S={}
for k,b in C.items():
    b,h=(b.split('|fn ',1)+[''])[:2] if '|fn ' in b else (b,''); h='fn '+h if h else ''
    S[k]=D+h+f'fn f(n: usize, m: usize, i: usize, c: bool, d: bool) -> unit {{{b} }}\nfn main() -> unit {{ '+' '.join(f'f({r});' for r in RUN)+' unit }\n'
for k,b in W.items(): S[k]=D+b+'\nfn main() -> unit { unit }\n'
for k in list(S):   # main を空にしても同じ判定
    if k in C: S[k+'#nomain']=re.sub(r'fn main\(\).*',r'fn main() -> unit { unit }',S[k])
# 入れ子（Outer）は範囲外の型なので、使う例にだけ宣言する（候補の後に直した。前は全例が宣言で断られた）
NO=lambda t:''.join(l+'\n' for l in t.rstrip('\n').split('\n') if not re.match(r'(sum Outer|fn endouter)\b',l))
D1=NO(D)
S={k:t if k.startswith('nested') else NO(t) for k,t in S.items()}
def chk(k,t):
    q=subprocess.run([k,'--check','/dev/stdin'],input=t,capture_output=True,text=True,timeout=60); e=q.stderr
    return 'OK' if q.returncode==0 else 'CRASH' if q.returncode<0 or 'INTERNAL' in e else e[e.find('[')+1:e.find(']')]
FAIL='#include <stdlib.h>\nvoid *__real_malloc(size_t);void *__real_calloc(size_t,size_t);static long k=-2;static int no(void){if(k==-2){char*e=getenv("NTH");k=e?atol(e):-1;}return k>=0&&k--==0;}\nvoid *__wrap_malloc(size_t n){return no()?0:__real_malloc(n);}void *__wrap_calloc(size_t a,size_t b){return no()?0:__real_calloc(a,b);}\n'
def run(k,t):
    with tempfile.TemporaryDirectory() as d:
        open(d+'/i.nl','w').write(t); open(d+'/w.c','w').write(FAIL)
        q=subprocess.run([k,'--emit-c17-to',d+'/o.c',d+'/i.nl'],capture_output=True,text=True)
        if q.returncode: return 'C17 refuses '+q.stderr[:90]
        q=subprocess.run(['gcc-14','-std=c17','-g','-w','-fsanitize=address,undefined','-fno-sanitize-recover=all','-Wl,--wrap=malloc,--wrap=calloc',d+'/o.c',d+'/w.c','-o',d+'/x'],capture_output=True,text=True)
        if q.returncode: return 'cc '+q.stderr[:200]
        for n in ['-1']+[str(i) for i in range(10)]:
            q=subprocess.run([d+'/x'],env={'NTH':n,'ASAN_OPTIONS':'detect_leaks=1'},capture_output=True,text=True)
            if q.returncode: return f'NTH={n} exit {q.returncode} '+q.stderr[:300]
    return 'ran'
if __name__=='__main__':
    V='-v' in sys.argv
    if '--dump' in sys.argv: print(S[sys.argv[-1]]); sys.exit()
    for k in [a for a in sys.argv[1:] if a[0]!='-']:
        c=collections.Counter()
        for n,t in S.items():
            r=chk(k,t); g='/ok' in n and not (n.startswith('nested') and chk(k,t)!='OK'); m='!!!' if r=='CRASH' or (r=='OK' and not g) else ' x ' if g and r!='OK' else '   '; c['ok' if g else 'bad',r=='OK']+=1
            if g and r=='OK' and '--run' in sys.argv and '#' not in n:
                r=run(k,t); c[r[:12]]+=1; m='   ' if r=='ran' else '!!!'
            if V or m!='   ': print(m,n,r)
        print(k,len(S),dict(c))
