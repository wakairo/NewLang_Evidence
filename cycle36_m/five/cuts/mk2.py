exec(open('mk.py').read().split("for d,n in")[0])
H2='fn g(s: span<write,u8>, i: usize, j: usize) -> u8 { if (i < len(s)) { if (j < len(s)) { f(element(s, i), element(s, j)) } else { u8(0) } } else { u8(0) } }\n'
EA='let e = element(s, i); let h = element(s, j); '
XY='let x = u8(3); let y = u8(5); let o = loan_write(x) { |w| loan_write(y) { |z| %s } };'
T='fn f(a: ref<write,u8>, b: ref<write,u8>, c: ref<write,u8>) -> u8 { store(a, u8(100)); store(b, u8(200)); read(c) }\n'
SUM='sum T { A(u8), B, C(u8) }\n'
M='fn f(t: ref<write,T>, x: ref<write,u8>) -> u8 { match t { A(q) => { store(t, T::B); u8(1) }, B => { store(x, u8(7)); u8(100) }, C(q) => { store(t, T::B); u8(2) } } }\n'
TT='let t = T::A(u8(3)); let v = T::B; let x = u8(0); let o = loan_write(t) { |w| loan_write(v) { |z| loan_write(x) { |k| %s } } };'
Q={
'param_ij':(F2+H2,ARR%'g(s, i, j)'),
'param_01':(F2+H2,ARR%'g(s, usize(0), usize(1))'),
'eS_ij':(S+FS,ARS%(ij%(EA+'f(e, h@a)'))),
'eS_ii_b':(S+FS,ARS%(ij%(EA+'f(e, e@b)'))),
'eS_01':(S+FS,ARS%'let e = element(s, usize(0)); let h = element(s, usize(1)); f(e, h@a)'),
'eS_aa':(S+F2,ARS%(ij%(EA+'f(e@a, h@a)'))),
'eS_3':(S+T3,ARS%(ij%(EA+'f(e, e@a, h@a)'))),
'sS_ij':(S+SS,ARS%(ij%(EA+'f(s, e@a, h@a)'))),
'sS_ab':(S+SS,ARS%(ij%(EA+'f(s, e@a, e@b)'))),
'sS_01':(S+SS,ARS%'let e = element(s, usize(0)); let h = element(s, usize(1)); f(s, e@a, h@a)'),
'j_ref':(F2,XY%'let r = if (c) { w } else { z }; f(w, r)'),
'j_ref_r':(F2,XY%'let r = if (c) { w } else { z }; f(r, w)'),
'j_both':(F2,XY%'let r = if (c) { w } else { z }; let q = if (d) { w } else { z }; f(r, q)'),
'j_3':(T3.replace('ref<write,S>','ref<write,u8>'),XY%'let r = if (c) { w } else { z }; f(w, w, r)'),
'all3':(T,XY%'f(w, w, w)'),
'bc':(T,XY%'f(z, w, w)'),
'sum_sel':(SUM+M,TT%'let r = if (c) { w } else { z }; f(r, k)'),
'sum_B':(SUM+M,TT%'f(z, k)'),
}
import os
for k,(f,b) in Q.items():
    for n,x in(('bad',254),('ok',0)):
        open(f'{k}.{n}.nl','w').write(f'{f}export(c) fn go(i: usize, j: usize, c: bool, d: bool) -> u8 {{ {b} o + u8({x}) }}\n')
