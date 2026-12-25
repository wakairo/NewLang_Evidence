# HeapArray の文案（#2491 issuecomment-8053104261、replace を除く）への反例。実装を見る前に固定した組。
# python3 heap.py newlangc  … ok と bad の判定を並べる。bad が OK なら誤受理。まだどのコンパイラでも動かしていない。
import subprocess,sys
P='''struct Text { data: HeapArray<u8>, used: usize }
struct Two { p: HeapArray<u8>, q: HeapArray<u8> }
fn see(x: u8) -> unit { unit }
fn drop(t: Text) -> unit { let Text { data, used } = t; release_heap(data) }
fn at(s: span<read,u8>, i: usize) -> u8 { if (i < len(s)) { read(element(s, i)) } else { u8(0) } }
'''
G=lambda n,size,undo='':f' let {n} = match try_heap_array<u8>({size}) {{ None => {{ {undo}return unit; }}, Some(k) => {{ k }}, }};\n'
A=G('a','n'); AB=A+G('b','m','release_heap(a); ')
FA=' release_heap(a);'; FB=' release_heap(a); release_heap(b);'
READ=lambda b,i,l:f' loan_read({b}) {{ |r| let s = array_span(r); if ({i} < {l}) {{ see(read(element(s, {i}))) }} else {{ unit }} }};\n'
C={}
def pair(name,why,ok,bad,top='',sig='n: usize, m: usize, i: usize, c: bool'):
    for k,b in (('ok',ok),('bad',bad)):
        t=''
        if isinstance(b,tuple): t,b=b
        C[f'{name}/{k}']=(why,P+top+t+f'fn f({sig}) -> unit {{\n{b}\n unit\n}}\nfn main() -> unit {{ f(usize(3), usize(1), usize(2), true); f(usize(0), usize(0), usize(0), false) }}\n')
pair('length','1',A+READ('a','i','len(s)')+FA, A+READ('a','i','n + usize(1)')+FA)
pair('other-length','2',AB+READ('a','i','n')+FB, AB+READ('a','i','m')+FB)
pair('swap-in-loan','2 swap(p, q) で長さが入れ替わる',AB+' loan_write(a) { |p| loan_write(b) { |q| let l = len(array_span(p)); if (i < l) { see(read(element(array_span(p), i))) } else { unit } } };'+FB,
     AB+' loan_write(a) { |p| loan_write(b) { |q| let l = len(array_span(p)); swap(p, q); if (i < l) { see(read(element(array_span(p), i))) } else { unit } } };'+FB)
pair('swap-in-call','2 呼んだ先の swap',(' fn ex(x: ref<write,Text>, y: ref<write,Text>) -> unit { unit }\n',AB+' let x = Text { data: a, used: n }; let y = Text { data: b, used: m }; loan_write(x) { |p| loan_write(y) { |q| let l = len(array_span(p@data)); ex(p, q); see(at(array_span(p@data), i)) } }; drop(x); drop(y);'),
     (' fn ex(x: ref<write,Text>, y: ref<write,Text>) -> unit { swap(x, y) }\n',AB+' let x = Text { data: a, used: n }; let y = Text { data: b, used: m }; loan_write(x) { |p| loan_write(y) { |q| let l = len(array_span(p@data)); ex(p, q); if (i < l) { see(read(element(array_span(p@data), i))) } else { unit } } }; drop(x); drop(y);'))
pair('replace-then-release','3 入れ替えて返った古い方を、借りている間に解放',AB+' loan_write(a) { |p| let s = array_span(p); see(at(s, i)) };'+FB,
     AB+' loan_write(a) { |p| let s = array_span(p); let old = replace(p, b); release_heap(old); see(at(s, i)) };'+FA)
pair('chosen-pair','2 腕で持ち主が入れ替わる',AB+' let t = if (c) { Two { p: a, q: b } } else { Two { p: b, q: a } }; let Two { p, q } = t;'+READ('p','i','len(s)')+' release_heap(p); release_heap(q);',
     AB+' let t = if (c) { Two { p: a, q: b } } else { Two { p: b, q: a } }; let Two { p, q } = t;'+READ('p','i','n')+' release_heap(p); release_heap(q);')
pair('loop-owner','2 loop の引数で持ち主が替わる',AB+' let Two { p, q } = loop (x = a, y = b, k = usize(0)) { if (k < i) { continue(y, x, k + usize(1)); } else { break Two { p: x, q: y }; } };'+READ('p','i','len(s)')+' release_heap(p); release_heap(q);',
     AB+' let Two { p, q } = loop (x = a, y = b, k = usize(0)) { if (k < i) { continue(y, x, k + usize(1)); } else { break Two { p: x, q: y }; } };'+READ('p','i','n')+' release_heap(p); release_heap(q);')
SH=' fn other(b: HeapArray<u8>) -> HeapArray<u8> { let o = match try_heap_array<u8>(usize(1)) { None => { return b; }, Some(k) => { k }, }; release_heap(b); o }\n'
pair('call-returns-other','2 渡した持ち主と、返った持ち主は別',(SH,A+' let z = other(a);'+READ('z','i','len(s)')+' release_heap(z);'),(SH,A+' let z = other(a);'+READ('z','i','n')+' release_heap(z);'))
pair('stale-zero','2 確保直後のゼロが、書いた後も残る',A+' let u = Array<u8,4>{u8(1), u8(2), u8(3), u8(4)}; loan_write(a) { |w| let s = array_span(w); if (i < len(s)) { store(element(s, i), u8(9)); let v = usize(read(element(s, i))); loan_read(u) { |t| if (v < usize(4)) { see(read(element(array_span(t), v))) } else { unit } } } else { unit } };'+FA,
     A+' let u = Array<u8,4>{u8(1), u8(2), u8(3), u8(4)}; loan_write(a) { |w| let s = array_span(w); if (i < len(s)) { store(element(s, i), u8(9)); let v = usize(read(element(s, i))); loan_read(u) { |t| see(read(element(array_span(t), v))) } } else { unit } };'+FA)
pair('release-in-loan','4',A+' loan_read(a) { |r| see(at(array_span(r), i)) };'+FA, A+' loan_read(a) { |r| let s = array_span(r); release_heap(a); see(at(s, i)) };')
pair('move-in-loan','4 束に入れて動かす',A+' loan_read(a) { |r| see(at(array_span(r), i)) }; drop(Text { data: a, used: n });', A+' loan_read(a) { |r| let s = array_span(r); drop(Text { data: a, used: n }); see(at(s, i)) };')
pair('sibling-loan','4 片方のfieldを借りたまま、全体を分解',A+' let x = Text { data: a, used: n }; loan_read(x) { |r| see(at(array_span(r@data), i)) }; drop(x);',
     A+' let x = Text { data: a, used: n }; loan_read(x) { |r| let s = array_span(r@data); let Text { data, used } = x; release_heap(data); see(at(s, i)) };')
pair('argument-order','4 左の引数の範囲が生きている間に、右で解放',A+' loan_read(a) { |r| see(at(array_span(r), i)) };'+FA,
     (' fn gone(b: HeapArray<u8>) -> usize { release_heap(b); usize(0) }\n',A+' loan_read(a) { |r| see(at(array_span(r), gone(a))) };'))
pair('mode','4 read の束から write の範囲',A+' let x = Text { data: a, used: n }; loan_write(x) { |r| let s = array_span(r@data); if (i < len(s)) { store(element(s, i), u8(1)) } else { unit } }; drop(x);',
     A+' let x = Text { data: a, used: n }; loan_read(x) { |r| let s = array_span(r@data); if (i < len(s)) { store(element(s, i), u8(1)) } else { unit } }; drop(x);')
pair('element-pointer','3 要素の ptr を残し、解放後に借り直す',A+' loan_read(a) { |r| let s = array_span(r); if (i < len(s)) { let e = element(s, i); see(read(e)) } else { unit } };'+FA,
     G('a','usize(3)')+' let p = loan_read(a) { |r| let s = array_span(r); let e = element(s, usize(0)); ptr_from_ref(e) };'+FA+' loan_read_ptr(p) { |r| see(read(r)) };')
pair('payload','3 直和の中の持ち主。親を入れ替え、古い方を解放',G('a','n')+' let o = Option<HeapArray<u8>>::Some(a); match o { None => { unit }, Some(k) => { loan_read(k) { |r| see(at(array_span(r), i)) }; release_heap(k) }, };',
     G('a','n')+' let o = Option<HeapArray<u8>>::Some(a); loan_write(o) { |w| match w { None => { unit }, Some(r) => { let s = array_span(r); let old = replace(w, Option<HeapArray<u8>>::None); match old { None => { unit }, Some(k) => { release_heap(k) }, }; see(at(s, i)) }, } }; match o { None => { unit }, Some(k) => { release_heap(k) }, };')
pair('twice','5',A+FA, A+FA+FA)
pair('forgotten','5',A+FA, A)
pair('failure-arm','5 2つ目の失敗で1つ目を忘れる',AB+FB, A+G('b','m')+FB)
pair('early-return','5',A+' if (c) { release_heap(a); return unit; } else { unit };'+FA, A+' if (c) { return unit; } else { unit };'+FA)
pair('one-arm','5',A+' if (c) { release_heap(a) } else { release_heap(a) };', A+' if (c) { release_heap(a) } else { unit };')
pair('empty-owner','5 長さ0でも責務は1つ',G('a','usize(0)')+FA, G('a','usize(0)'))
pair('loop-release','5 loop の2周目',A+' loop (k = usize(0)) { if (k < i) { continue(k + usize(1)); } else { break unit; } };'+FA, A+' loop (k = usize(0)) { if (k < i) { release_heap(a); continue(k + usize(1)); } else { break unit; } };')
pair('overflow','1 要求があふれたのに Some と見なす',A+FA, ' let a = match try_heap_array<u64>(usize(18446744073709551615)) { None => { return unit; }, Some(k) => { k }, }; loan_read(a) { |r| let s = array_span(r); let v = read(element(s, len(s))); unit }; release_heap(a);')
if __name__=='__main__':
    for n,(why,s) in C.items():
        if len(sys.argv)<2: print('=====',n,why,'\n'+s); continue
        q=subprocess.run([sys.argv[1],'--check','/dev/stdin'],input=s.encode(),capture_output=True,timeout=60); t=(q.stdout+q.stderr).decode(errors='replace')
        r='OK' if q.returncode==0 else t[t.find('['):t.find(']')+1]
        print('!!!' if (n.endswith('bad') and r=='OK') or 'internal' in t else '   ',n,r)
