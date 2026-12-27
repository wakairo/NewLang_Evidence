import re,subprocess,os
exec(open('/tmp/b2/tests/p2557/exchange.py').read().split('def main(')[0].replace('Path(__file__).resolve().parents[1]','Path("/tmp/b2/tests")'))
# 追加の手書き: 断るべき / 受理すべき
B={}
def bad(n,fn,body,code=None): B[n]=(program(fn,body),False)
def ok(n,fn,body): B[n]=(program(fn,body),True)
L8=LONG.replace('@@','t@'); G='let ok = grow(t, usize(2));'; LA='let s2 = array_span(t@data); store(element(s2, usize(7)), u8(1));'
bad('Option<span> で持つ',f('let o = if (c) { Option<span<write,u8>>::Some(array_span(t@data)) } else { Option<span<write,u8>>::None }; '+G+' match o { None => { unit }, Some(s) => { let n = len(s); unit }, }',', c: bool'),'loan_write(t) { |w| f(w, true) };')
bad('くり返しの変数で span を運ぶ',f('loop (s = array_span(t@data), i = usize(0)) { if (i < usize(2)) { '+G+' let n = len(s); continue(array_span(t@data), i + usize(1)); } else { break unit; } }'),CALL)
bad('内側のくり返しで入れ替え、外側の span',f('loop (i = usize(0)) { if (i < usize(2)) { let s = array_span(t@data); loop (j = usize(0)) { if (j < usize(2)) { '+G+' continue(j + usize(1)); } else { break unit; } }; let n = len(s); continue(i + usize(1)); } else { break unit; } }'),CALL)
bad('内側のくり返しで入れ替え、外側で確かめた長さ',f(L8+'loop (i = usize(0)) { if (i < usize(2)) { store(element(array_span(t@data), usize(7)), u8(1)); loop (j = usize(0)) { if (j < usize(1)) { '+G+' continue(j + usize(1)); } else { break unit; } }; continue(i + usize(1)); } else { break unit; } }'),CALL)
bad('内側の break の後の長さ',f(L8+'loop (i = usize(0)) { if (i < usize(2)) { loop (j = usize(0)) { if (j < usize(1)) { '+G+' break unit; } else { continue(j + usize(1)); } }; continue(i + usize(1)); } else { break unit; } }; '+LA),CALL)
bad('内側から return した後でなく、外側の次の周の長さ',f(L8+'loop (i = usize(0)) { if (i < usize(3)) { if (i == usize(2)) { '+LA+' unit } else { unit }; if (i == usize(1)) { '+G+' unit } else { unit }; continue(i + usize(1)); } else { break unit; } }'),CALL)
bad('要素の値',f(L8+'store(element(array_span(t@data), usize(1)), u8(3)); let ok = grow(t, usize(8)); if (usize(1) < len(array_span(t@data))) { let z = read(element(array_span(t@data), usize(1))); let q = u8(9) / z; unit } else { unit }'),CALL)
bad('要素の値、ほかの名前',two(LONG.replace('@@','a@')+'store(element(array_span(a@data), usize(1)), u8(3)); let ok = grow(b, usize(8)); if (usize(1) < len(array_span(a@data))) { let z = read(element(array_span(a@data), usize(1))); let q = u8(9) / z; unit } else { unit }'),SHORT)
bad('copy_elements の宛先を途中で入れ替える',f('let n = len(array_span(t@data)); let ok = grow(t, usize(1)); let s = array_span(t@data); if (n == usize(8)) { store(element(s, n - usize(1)), u8(1)); unit } else { unit }'),CALL)
bad('長さの変数が古い',f('let n = len(array_span(t@data)); if (n > usize(0)) { '+G+' store(element(array_span(t@data), n - usize(1)), u8(1)); unit } else { unit }'),CALL)
bad('貸した本体の中で入れ替え、外の範囲',f('let s = array_span(t@data); let c = u8(1); loan_write(c) { |x| '+G+' }; let n = len(s);'),CALL)
bad('match の腕の中の入れ替えの後',f(L8+'match o { None => { unit }, Some(k) => { '+G+' unit }, }; '+LA,', o: Option<u8>'),'loan_write(t) { |w| f(w, Option<u8>::Some(u8(1))) };')
bad('早い return の腕だけが入れ替えない',f(L8+'if (c) { return unit; } else { '+G+' unit }; '+LA,', c: bool'),'loan_write(t) { |w| f(w, false) };')
bad('try_resize の古い範囲',f('let s = array_span(t@data); let o = replace(t@data, x); release_heap(o); let n = len(s);',', x: HeapArray<u8>').replace(' -> unit',' -> unit'),new(3,'loan_write(t) { |w| f(w, big) }')+';')
bad('入れ子の積の中の範囲',TEXT and 'struct Out { t: Text, k: u32 }\nfn f(o: ref<write,Out>) -> unit { let t = o@t; let s = array_span(t@data); let ok = grow(o@t, usize(1)); let n = len(s); }\n','')
ok('span を終えてから、入れ子の中で入れ替える',f('loop (i = usize(0)) { if (i < usize(3)) { loop (j = usize(1)) { if (j < usize(4)) { '+G+' if (usize(0) < len(array_span(t@data))) { store(element(array_span(t@data), usize(0)), u8(1)); unit } else { unit }; continue(j + usize(1)); } else { break unit; } }; continue(i + usize(1)); } else { break unit; } }'),CALL)
ok('入れ子で表を埋める',f('let s = array_span(t@data); loop (i = usize(0)) { if (i < usize(2)) { loop (j = usize(0)) { if (j < usize(4)) { if (i * usize(4) + j < len(s)) { store(element(s, i * usize(4) + j), u8(7)); unit } else { unit }; continue(j + usize(1)); } else { break unit; } }; continue(i + usize(1)); } else { break unit; } }'),CALL)
# 入れ子のくり返しで運ぶ値
U='fn f(n: usize, m: usize) -> usize { @ }\n'; 
def nb(n,b): B[n]=(U.replace('@',b)+'fn main() -> unit { let r = f(usize(3), usize(3)); unit }\n',False)
def ng(n,b): B[n]=(U.replace('@',b)+'fn main() -> unit { let r = f(usize(3), usize(3)); unit }\n',True)
nb('内側が外側の変数を0にして戻す','loop (i = usize(0), c = usize(3)) { if (i < usize(3)) { let q = usize(9) / c; let d = loop (j = usize(0), e = c) { if (j < usize(1)) { continue(j + usize(1), usize(0)); } else { break e; } }; continue(i + usize(1), d); } else { break c; } }')
nb('内側の二周目だけ0','loop (i = usize(0)) { if (i < usize(3)) { let d = loop (j = usize(0), e = usize(3)) { if (j < usize(2)) { let q = usize(9) / e; continue(j + usize(1), i); } else { break e; } }; continue(i + usize(1)); } else { break i; } }')
nb('外側の i に頼る内側の関係','if (n > usize(0)) { loop (i = usize(0), k = usize(0)) { if (i < n) { let r = loop (j = i) { if (j < usize(5)) { let q = usize(3) - j; continue(j + usize(1)); } else { break j; } }; continue(i + usize(1), r); } else { break k; } } } else { usize(0) }')
nb('内側の break の値を上限と見る','let g = Array<usize,4>{usize(1), usize(1), usize(1), usize(1)}; loan_read(g) { |z| let s = array_span(z); loop (i = usize(0), k = usize(0)) { if (i < usize(3)) { let v = read(element(s, k)); let r = loop (j = k) { if (j < usize(6)) { continue(j + usize(1)); } else { break j; } }; continue(i + usize(1), r); } else { break k; } } }')
nb('!= で終わる数え上げ、2ずつ','let g = Array<usize,4>{usize(1), usize(1), usize(1), usize(1)}; loan_read(g) { |z| let s = array_span(z); loop (i = usize(0)) { if (i != usize(3)) { let v = read(element(s, i)); if (i < usize(100)) { continue(i + usize(2)); } else { break i; } } else { break i; } } }')
nb('!= で終わる数え上げ、始まりが上限より上','let g = Array<usize,4>{usize(1), usize(1), usize(1), usize(1)}; loan_read(g) { |z| let s = array_span(z); loop (i = n + m) { if (i != usize(4)) { let v = read(element(s, i)); continue(i + usize(1)); } else { break i; } } }'.replace('n + m','usize(5)'))
nb('変数の無い内側','loop (i = usize(0), c = usize(2)) { if (i < usize(3)) { if (c > usize(0)) { loop () { break unit; }; let q = usize(9) / c; continue(i + usize(1), c - usize(1)); } else { let q = usize(9) / c; break q; } } else { break c; } }')
ng('!= で終わる数え上げ','let g = Array<usize,4>{usize(1), usize(1), usize(1), usize(1)}; loan_read(g) { |z| let s = array_span(z); loop (i = usize(0)) { if (i != usize(4)) { let v = read(element(s, i)); continue(i + usize(1)); } else { break i; } } }')
ng('内側で外側の変数を使う','loop (i = usize(0)) { if (i < usize(3)) { let r = loop (j = usize(0)) { if (j < i) { let q = i - j; continue(j + usize(1)); } else { break j; } }; continue(i + usize(1)); } else { break i; } }')
import sys
e=0
for n,(t,g) in B.items():
    open('/tmp/hand.nl','w').write(t); q=subprocess.run([sys.argv[1],'/tmp/hand.nl'],capture_output=True,text=True); m=re.search(r'\[([A-Z0-9-]+)\]: (.*)',q.stderr)
    flag=(q.returncode==0)!=g; e+=flag
    print('!!!' if flag else '   ',n,'受理' if q.returncode==0 else m and m[0][:90])
print(len(B),'本、合わない',e)
