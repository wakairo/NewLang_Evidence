# 呼ぶ側の状態だけが違う2つの呼び方。使い回しの有無で合否が変わらないか
import subprocess, sys
W='struct W { size: usize, other: usize }\nsum V { A(usize), B(bool), }\n'
AB='let a = W { size: usize(3), other: usize(3) }; let v = V::A(usize(3)); let g = Array<usize,4>{usize(1), usize(1), usize(1), usize(1)}; '
H={'set':'fn h(x: ref<write,W>) -> unit { store(x@size, usize(0)); unit }','setv':'fn h(x: ref<write,V>) -> unit { store(x, V::B(true)); unit }','mat':'fn h(x: ref<read,V>) -> usize { match x { A(k) => { read(k) }, B(b) => { usize(0) }, } }','if':'fn h(x: ref<read,W>) -> usize { if (read(x@size) == usize(0)) { usize(1) } else { read(x@other) } }','loc':'fn h(n: usize) -> usize { let c = n; loan_exclusive_read(c) { |e| read(e) } }','locw':'fn h(x: ref<read,W>) -> usize { let c = read(x@size); loan_exclusive_read(c) { |e| read(e) } }'}
C=[('set','loan_write(a) { |x| @ };','h(x);','let e = x@size; h(x); let z = read(e);'),
('set','loan_write(a) { |x| @ };','h(x);','loan_exclusive_read(x@size) { |e| h(x); let z = read(e); };'),
('set','loan_write(a) { |x| @ };','h(x);','loan_read(x) { |e| h(x); };'),
('setv','loan_write(v) { |x| @ };','h(x);','match x { A(k) => { h(x); let z = read(k); unit }, B(b) => { unit }, };'),
('setv','loan_write(v) { |x| @ };','h(x);','match x { A(k) => { let q = k; h(x); store(q, usize(1)); unit }, B(b) => { h(x); unit }, };'),
('mat','loan_write(v) { |x| @ };','let r# = h(x);','match x { A(k) => { let r# = h(x); unit }, B(b) => { unit }, };'),
('if','loan_write(a) { |x| @ };','let r# = h(x);','let f# = x@size; let r# = h(x);'),
('if','@','let r# = loan_read(a) { |x| h(x) };','let r# = loan_exclusive_read(a) { |x| loan_read(a) { |y| h(y) } };'),
('if','@','let r# = loan_read(a) { |x| h(x) };','let r# = loan_read(a) { |x| loan_exclusive_read(g) { |y| h(x) } };'),
('loc','@','let r# = h(usize(1));','let r# = loan_exclusive_read(g) { |y| h(usize(1)) };'),
('locw','@','let r# = loan_read(a) { |x| h(x) };','let r# = loan_read(a) { |x| loan_exclusive_read(g) { |y| h(x) } };'),
('set','@','loan_write(a) { |x| h(x) };','loop (i = usize(0)) { if (i < usize(2)) { loan_write(a) { |x| h(x) }; continue(i + usize(1)); } else { break unit; } };')]
bad=0;n=0
for h,f,g,b in C:
  for q in('良','悪','良悪','悪良','良良悪'):
    body=' '.join(f.replace('@',(g if c=='良' else b)).replace('#',str(i)) for i,c in enumerate(q))
    for defn in(0,1):
      t=W+H[h]+('\nfn d1() -> unit { '+AB+body+' unit }\nfn main() -> unit { d1() }\n' if defn else '\nfn main() -> unit { '+AB+body+' unit }\n'); open('/tmp/callerstate.nl','w').write(t); r=[]
      for k in(*sys.argv[1:],):
        z=subprocess.run([k,'--check','/tmp/callerstate.nl'],capture_output=True,text=True); r.append(z.stderr.split('\n')[0][:120] or '受理')
      n+=1; bad+=r[0]!=r[1]
      if r[0]!=r[1] or (q=='悪' and not defn): print('!!!' if r[0]!=r[1] else '   ',h,b[:50],q,r[0] if r[0]==r[1] else r)
print(n,'違い',bad)
