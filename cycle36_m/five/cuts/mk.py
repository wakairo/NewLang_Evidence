# each: functions, body; every program is WRONG (some input makes the last addition overflow)
S='struct S { a: u8, b: u8 }\n'
F2='fn f(a: ref<write,u8>, b: ref<write,u8>) -> u8 { store(a, u8(100)); store(b, u8(1)); read(a) }\n'
FS='fn f(s: ref<write,S>, b: ref<write,u8>) -> u8 { store(s@a, u8(100)); store(b, u8(1)); read(s@a) }\n'
SP='fn f(s: span<write,u8>, b: ref<write,u8>) -> u8 { if (usize(0) < len(s)) { store(element(s, usize(0)), u8(100)); store(b, u8(1)); read(element(s, usize(0))) } else { u8(0) } }\n'
SQ='fn f(s: span<write,u8>, a: ref<write,u8>, b: ref<write,u8>) -> u8 { store(a, u8(100)); store(b, u8(1)); read(a) }\n'
SS='fn f(s: span<write,S>, a: ref<write,u8>, b: ref<write,u8>) -> u8 { store(a, u8(100)); store(b, u8(1)); read(a) }\n'
T3='fn f(s: ref<write,S>, a: ref<write,u8>, b: ref<write,u8>) -> u8 { store(a, u8(100)); store(b, u8(1)); read(a) }\n'
ARR='let t = Array<u8,3>{u8(1), u8(2), u8(3)}; let o = loan_write(t) { |w| let s = array_span(w); %s };'
ARS='let t = Array<S,2>{S { a: u8(1), b: u8(2) }, S { a: u8(3), b: u8(4) }}; let o = loan_write(t) { |w| let s = array_span(w); %s };'
V='let v = S { a: u8(3), b: u8(5) }; let u = S { a: u8(3), b: u8(5) }; let o = loan_write(v) { |w| loan_write(u) { |z| %s } };'
ij='if (i < len(s)) { if (j < len(s)) { %s } else { u8(0) } } else { u8(0) }'
P={
'idx_ij':(F2,ARR%(ij%'f(element(s, i), element(s, j))')),
'idx_0j':(F2,ARR%(ij%'f(element(s, usize(0)), element(s, j))')),
'idx_apart':(F2,ARR%'f(element(s, usize(0)), element(s, usize(1)))'),
'idx_S_ij':(S+FS,ARS%(ij%'f(element(s, i), element(s, j)@a)')),
'idx_S_ii_b':(S+FS,ARS%(ij%'f(element(s, i), element(s, i)@b)')),
'idx_S_01':(S+FS,ARS%'f(element(s, usize(0)), element(s, usize(1))@a)'),
'idx_Saa':(S+F2,ARS%(ij%'f(element(s, i)@a, element(s, j)@a)')),
'span_j':(SP,ARR%(ij%'f(s, element(s, j))')),
'span_1':(SP,ARR%'f(s, element(s, usize(1)))'),
'span_ij':(SQ,ARR%(ij%'f(s, element(s, i), element(s, j))')),
'span_01':(SQ,ARR%'f(s, element(s, usize(0)), element(s, usize(1)))'),
'span_S_ij':(S+SS,ARS%(ij%'f(s, element(s, i)@a, element(s, j)@a)')),
'span_S_ab':(S+SS,ARS%(ij%'f(s, element(s, i)@a, element(s, i)@b)')),
'if_ref':(S+F2,V%'let r = if (c) { w@a } else { z@a }; f(w@a, r)'),
'if_ref2':(S+F2,V%'let r = if (c) { w@a } else { w@b }; f(w@a, r)'),
'if_ref3':(S+FS,V%'let r = if (c) { w } else { z }; f(r, w@a)'),
'if_both':(S+F2,V%'let r = if (c) { w@a } else { z@a }; let q = if (d) { w@a } else { z@a }; f(r, q)'),
'if_3':(S+T3,V%'let r = if (c) { w@a } else { w@b }; f(w, w@a, r)'),
'three_ab':(S+T3,V%'f(w, w@a, w@b)'),
'three_other':(S+T3,V%'f(w, w@a, z@a)'),
'S_b':(S+FS,V%'f(w, w@b)'),
'S_z':(S+FS,V%'f(w, z@a)'),
'nested_ij':('fn g(a: ref<write,u8>, b: ref<write,u8>) -> u8 { f(a, b) }\n'+F2,ARR%(ij%'g(element(s, i), element(s, j))')),
}
# the same aliases, where it is right: both names are the same storage, the answer is 1
G={
'idx_ii':(F2,ARR%(ij%'f(element(s, i), element(s, i))')),
'idx_S_ii':(S+FS,ARS%(ij%'f(element(s, i), element(s, i)@a)')),
'S_a':(S+FS,V%'f(w, w@a)'),
'three_aa':(S+T3,V%'f(w, w@a, w@a)'),
'span_ii':(SQ,ARR%(ij%'f(s, element(s, i), element(s, i))')),
}
for d,n in((P,'bad'),(G,'good')):
    for k,(f,b) in d.items():
        open(f'{k}.{n}.nl','w').write(f'{f}export(c) fn go(i: usize, j: usize, c: bool, d: bool) -> u8 {{ {b} o + u8(254) }}\n')
        if n=='bad': open(f'{k}.ok.nl','w').write(f'{f}export(c) fn go(i: usize, j: usize, c: bool, d: bool) -> u8 {{ {b} o + u8(155) }}\n')
