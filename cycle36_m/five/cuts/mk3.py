exec(open('mk2.py').read().split("import os")[0])
T1='fn f(a: ref<write,u8>, b: ref<write,u8>, c: ref<write,u8>) -> u8 { store(c, u8(1)); store(a, u8(100)); read(c) }\n'
T2='fn f(a: ref<write,u8>, b: ref<write,u8>, c: ref<write,u8>) -> u8 { store(b, u8(1)); store(a, u8(100)); read(b) }\n'
Z='struct Z { a: u8, b: u8 }\nstruct Y { s: Z, k: u8 }\n'
FZ='fn f(y: ref<write,Y>, q: ref<write,u8>) -> u8 { store(y@s@a, u8(1)); store(q, u8(100)); read(y@s@a) }\n'
VY='let v = Y { s: Z { a: u8(3), b: u8(5) }, k: u8(7) }; let o = loan_write(v) { |w| %s };'
P2='fn f(a: ref<write,u8>, b: ref<write,u8>) -> u8 { store(a, u8(1)); store(b, u8(100)); read(a) }\n'
SH='sum Sh { Two(u8), No }\nfn f(w: ref<write,Sh>) -> unit { match w { Two(q) => { unit }, No => { store(w, Sh::Two(u8(0))) }, } }\n'
SP='sum Sh { Two(u8), No }\nfn f(s: span<write,Sh>) -> unit { if (usize(1) < len(s)) { let w = element(s, usize(1)); match w { Two(q) => { unit }, No => { store(w, Sh::Two(u8(0))) }, } } else { unit } }\n'
LOOK=' let o = match v { Two(q) => { u8(1) }, No => { u8(0) }, };'
R={
'cab_all':(T1,XY%'f(w, w, w)'),'cab_ac':(T1,XY%'f(w, z, w)'),'bab_all':(T2,XY%'f(w, w, w)'),
'deep_a':(Z+FZ,VY%'f(w, w@s@a)'),'deep_sel':(Z+FZ,VY%'let r = w@s; let p = r@a; f(w, p)'),
'var_sel':(SH,'let t = Sh::Two(u8(3)); let v = Sh::No; loan_write(t) { |w| loan_write(v) { |z| let r = if (c) { w } else { z }; f(r) } };'+LOOK),
'var_sel2':(SH,'let t = Sh::Two(u8(3)); let v = Sh::No; loan_write(t) { |w| loan_write(v) { |z| let r = if (c) { z } else { w }; f(r) } };'+LOOK),
'var_No':(SH,'let v = Sh::No; loan_write(v) { |z| f(z) };'+LOOK),
'var_dyn':(SH,'let v = if (c) { Sh::Two(u8(3)) } else { Sh::No }; loan_write(v) { |z| f(z) };'+LOOK),
'var_el':(SH,'let t = Array<Sh,2>{Sh::Two(u8(3)), Sh::No}; loan_write(t) { |z| let s = array_span(z); if (i < len(s)) { let e = element(s, i); f(e) } else { unit } }; let o = loan_read(t) { |z| let e = element(array_span(z), usize(1)); match e { Two(q) => { u8(1) }, No => { u8(0) }, } };'),
'var_span':(SP,'let t = Array<Sh,2>{Sh::Two(u8(3)), Sh::No}; loan_write(t) { |z| f(array_span(z)) }; let o = loan_read(t) { |z| let e = element(array_span(z), usize(1)); match e { Two(q) => { u8(1) }, No => { u8(0) }, } };'),
}
for k,(f,b) in R.items():
    for n,x in(('bad',255 if 'var' in k else 254),('ok',0)):
        open(f'{k}.{n}.nl','w').write(f'{f}export(c) fn go(i: usize, j: usize, c: bool, d: bool) -> u8 {{ {b} o + u8({x}) }}\n')
