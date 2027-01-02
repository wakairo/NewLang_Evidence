# 行8-1、12a、4、10、22 の形を少しずつ替えた、正しい例と誤った例
import subprocess,sys
H='unchecked extern(c) fn h() -> u8;\nstruct S { a: u8, b: u8 }\n'
T={
'8-1 前の値':('fn f(s: ref<write,u8>, v: u8) -> u8 { replace(s, v) }','let v = u8(3); let o = loan_write(v) { |w| f(w, u8(7)) }; o + u8(%s)',200,253),
'8-1 置いた引数':('fn f(s: ref<write,u8>, v: u8) -> unit { store(s, v) }','let v = u8(99); loan_write(v) { |w| f(w, u8(7)) }; v + u8(%s)',200,249),
'8-1 前の値、実行時':('fn f(s: ref<write,u8>, v: u8) -> u8 { replace(s, v) }','let v = if (a < u8(50)) { a } else { u8(0) }; let o = loan_write(v) { |w| f(w, u8(7)) }; o + u8(%s)',200,220),
'8-1 置いた引数、実行時':('fn f(s: ref<write,u8>, v: u8) -> unit { store(s, v) }','let k = if (a < u8(50)) { a } else { u8(0) }; let v = u8(99); loan_write(v) { |w| f(w, k) }; v + u8(%s)',200,220),
'8-1 欄の前の値':('fn f(s: ref<write,S>, v: u8) -> u8 { replace(s@a, v) }','let v = S { a: u8(3), b: u8(9) }; let o = loan_write(v) { |w| f(w, u8(7)) }; o + u8(%s)',200,253),
'8-1 入替え':('fn f(s: ref<write,u8>, t: ref<write,u8>) -> unit { let x = read(s); let y = replace(t, x); store(s, y) }','let v = u8(3); let w = u8(250); loan_write(v) { |p| loan_write(w) { |q| f(p, q) } }; w + u8(%s)',200,253),
'8-1 同じ値だと言う（差）':('fn f(s: ref<write,usize>, v: usize) -> usize { replace(s, v) }','let k = if (b < usize(4)) { b } else { usize(0) }; let v = k; let o = loan_write(v) { |w| f(w, usize(7)) }; u8(o - k) + u8(%s)',0,None),
}
L={
'12a Option':('fn f(x: ref<read,Array<u8,4>>, k: usize) -> Option<usize> { if (k < usize(%s)) { Option<usize>::Some(k) } else { Option<usize>::None } }','let v = Array<u8,4>{u8(1),u8(2),u8(3),u8(4)}; loan_read(v) { |r| match f(r, b) { None => { u8(0) }, Some(i) => { read(element(array_span(r), i)) }, } }',4,5),
'12a span':('fn f(x: span<read,u8>, k: usize) -> Option<usize> { if (k %s len(x)) { Option<usize>::Some(k) } else { Option<usize>::None } }','let v = Array<u8,4>{u8(1),u8(2),u8(3),u8(4)}; loan_read(v) { |r| let s = array_span(r); match f(s, b) { None => { u8(0) }, Some(i) => { read(element(s, i)) }, } }','<','<='),
'12a 番号を返す':('fn f(x: span<read,u8>, k: usize) -> usize { if (k %s len(x)) { k } else { usize(0) } }','let v = Array<u8,4>{u8(1),u8(2),u8(3),u8(4)}; loan_read(v) { |r| let s = array_span(r); read(element(s, f(s, b))) }','<','<='),
'12a 実行時の長さ':('fn f(x: span<read,u8>, k: usize) -> Option<usize> { if (k %s len(x)) { Option<usize>::Some(k) } else { Option<usize>::None } }','match try_heap_array<u8>(b) { None => { u8(0) }, Some(x) => { let z = loan_read(x) { |r| let s = array_span(r); match f(s, usize(a)) { None => { u8(0) }, Some(i) => { read(element(s, i)) }, } }; release_heap(x); z }, }','<','<='),
'12a 探す（くり返し）':('fn f(x: span<read,u8>, k: u8) -> Option<usize> { loop (i = usize(0)) { if (i < len(x)) { if (read(element(x, i)) == k) { break Option<usize>::Some(i%s) } else { continue(i + usize(1)) } } else { break Option<usize>::None } } }','match try_heap_array<u8>(b) { None => { u8(0) }, Some(x) => { let z = loan_read(x) { |r| let s = array_span(r); match f(s, a) { None => { u8(0) }, Some(i) => { read(element(s, i)) }, } }; release_heap(x); z }, }','',' + usize(1)'),
}
def go(v,fn,body):
    open('/tmp/m/x.nl','w').write(H+fn+'\nexport(c) fn go(a: u8, b: usize) -> u8 { '+body+' }\nfn main() -> unit { unit }\n')
    r=subprocess.run([v,'--check','/tmp/m/x.nl'],capture_output=True,text=True); return '受理' if r.returncode==0 else r.stderr.split('[')[1].split(']')[0]+' '+r.stderr.split(': ',2)[2][:60].split('\n')[0]
for n,(f,b,g,w) in T.items():
    print(n,*[(go(v,f,b%g),go(v,f,b%w) if w is not None else '-') for v in sys.argv[1:]],sep=' | ')
for n,(f,b,g,w) in L.items():
    print(n,*[(go(v,f%g,b),go(v,f%w,b)) for v in sys.argv[1:]],sep=' | ')
