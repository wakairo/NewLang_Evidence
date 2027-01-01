import subprocess,re,sys
N=sys.argv[1]
H='struct H { data: HeapArray<u8>, n: u8 }\nstruct O { h: H, k: u8 }\n'
L='struct L { next: Option<ptr<L>>, k: u8 }\nstruct W { l: L, g: u8 }\n'
def mk(body): return 'match try_heap_array<u8>(usize(2)) { None => { unit }, Some(h0) => { let o = O { h: H { data: h0, n: u8(1) }, k: u8(2) };\n'+body+'\n unit }, };'
def two(body): return 'match try_heap_array<u8>(usize(2)) { None => { unit }, Some(a) => { match try_heap_array<u8>(usize(2)) { None => { release_heap(a); unit }, Some(b) => {\n'+body+'\n unit }, }; unit }, };'
FR='let O { h, k } = o; let H { data, n } = h; release_heap(data);'
M='fn main() -> unit { %s unit }\n'
P={
'H ok':H+M%mk(FR),
'H depth3':H+'struct P { o: O, z: u8 }\n'+M%mk('let p = P { o: o, z: u8(0) }; let P { o: q, z } = p; '+FR.replace('= o','= q')),
'H two inner':H+'struct P { a: H, b: H }\n'+M%two('let p = P { a: H { data: a, n: u8(1) }, b: H { data: b, n: u8(1) } }; let P { a: x, b: y } = p; let H { data: d1, n: n1 } = x; let H { data: d2, n: n2 } = y; release_heap(d1); release_heap(d2);'),
'H inner kept':H+M%mk('let O { h, k } = o;'),
'H inner data kept':H+M%mk('let O { h, k } = o; let H { data, n } = h;'),
'H outer kept':H+M%mk(''),
'H outer twice':H+M%mk('let O { h: h1, k: k1 } = o; '+FR+' let H { data: d1, n: n1 } = h1; release_heap(d1);'),
'H partial move o@h':H+M%mk('let h = o@h; let H { data, n } = h; release_heap(data);'),
'H chained o@h@n':H+M%mk('let m = o@h@n; '+FR),
'H copy k':H+M%mk('let m = o@k; '+FR),
'H loan o@h':H+M%mk('loan_read(o@h) { |r| let m = read(r@n); unit }; '+FR),
'H loan r@h':H+M%mk('loan_read(o) { |r| let m = read(r@k); unit }; '+FR),
'H loan r@h@n':H+M%mk('loan_read(o) { |r| let q = r@h; unit }; '+FR),
'H replace inner':H+'fn f(w: ref<write,H>, v: H) -> H { replace(w, v) }\n'+M%mk(FR),
'H ref<read,O> formal':H+'fn f(r: ref<read,O>) -> u8 { read(r@k) }\n'+M%mk('let m = loan_read(o) { |r| f(r) }; '+FR),
'H ref formal r@h':H+'fn g(r: ref<read,H>) -> u8 { read(r@n) }\nfn f(r: ref<read,O>) -> u8 { g(r@h) }\n'+M%mk('let m = loan_read(o) { |r| f(r) }; '+FR),
'H with LD inside':'struct H { data: HeapArray<u8>, life: LifetimeDomain }\nstruct O { h: H, k: u8 }\nfn f(o: O) -> unit { let O { h, k } = o; let H { data, life } = h; release_heap(data); finalize_domain(life); unit }\n'+M%'',
'LD beside H':H+'struct Q { h: H, life: LifetimeDomain }\nfn f(o: Q) -> unit { let Q { h, life } = o; let H { data, n } = h; release_heap(data); finalize_domain(life); unit }\n'+M%'',
'O in sum':H+'sum U { Nil, Full(O), }\nfn f(u: U) -> unit { match u { Nil => { unit }, Full(o) => { '+FR+' unit }, } }\n'+M%mk('f(U::Full(o));'),
'O in Option':H+'fn f(u: Option<O>) -> unit { match u { None => { unit }, Some(o) => { '+FR+' unit }, } }\n'+M%mk('f(Option<O>::Some(o));'),
'L ok':L+M%'let w = W { l: L { next: Option<ptr<L>>::None, k: u8(1) }, g: u8(2) }; let a = w@l; let b = a@k; let c = w@g;',
'L replace':L+M%'let w = W { l: L { next: Option<ptr<L>>::None, k: u8(1) }, g: u8(2) }; let old = loan_write(w@l) { |r| replace(r, L { next: Option<ptr<L>>::None, k: u8(3) }) }; let W { l, g } = w;',
'L loan chain r@l@k':L+M%'let w = W { l: L { next: Option<ptr<L>>::None, k: u8(1) }, g: u8(2) }; loan_read(w@l) { |r| let a = read(r@k); unit };',
'L in carrier':L+'struct C { life: LifetimeDomain, l: L }\nfn f(c: C) -> unit { let C { life, l } = c; finalize_domain(life); unit }\n'+M%'',
'L beside Heap':L+'struct C { d: HeapArray<u8>, l: L }\nfn f(c: C) -> unit { let C { d, l } = c; release_heap(d); unit }\n'+M%'',
'W in heap elems':L+M%'match try_heap_array<W>(usize(2)) { None => { unit }, Some(h) => { release_heap(h); unit }, };',
'L in Array':L+M%'let a = Array<L,1>{L { next: Option<ptr<L>>::None, k: u8(1) }};',
'L in family':L+'struct F<T: Copy> { a: T }\n'+M%'let f = F<L> { a: L { next: Option<ptr<L>>::None, k: u8(1) } };',
'W in Option':L+M%'let w = Option<W>::Some(W { l: L { next: Option<ptr<L>>::None, k: u8(1) }, g: u8(2) });',
'L ptr-only self':'struct L { next: ptr<L>, k: u8 }\nstruct W { l: L, g: u8 }\nfn f(l: L) -> W { W { l: l, g: u8(1) } }\n'+M%'',
'L holds W':'struct A { k: u8 }\nstruct L { next: Option<ptr<L>>, a: A }\nstruct W { l: L, g: u8 }\nfn f(l: L) -> W { W { l: l, g: u8(1) } }\n'+M%'',
'H+selflink':'struct N { next: Option<ptr<N>>, d: HeapArray<u8> }\nfn f(c: N) -> unit { let N { next, d } = c; release_heap(d); unit }\n'+M%'',
}
for k,s in P.items():
    f='/tmp/x.nl'; open(f,'w').write(s)
    r=subprocess.run([N,'--check',f],capture_output=True,text=True); m=(r.stdout+r.stderr).strip().split('\n')[0]
    r2=subprocess.run([N,'--emit-c17-to','/tmp/x.c',f],capture_output=True,text=True).returncode if r.returncode==0 else '-'
    print(f'{k:22}', 'ok C=%s'%r2 if r.returncode==0 else m[-150:])
