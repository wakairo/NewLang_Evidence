struct P { a: usize, b: usize }
sum S { A, B(usize) }
sum U { C, D }
fn id(v: usize) -> usize { v }
fn cl(v: usize) -> usize { if (v < usize(9)) { v } else { usize(9) } }
fn cz(v: usize) -> usize { if (v == usize(0)) { usize(1) } else { v } }
fn ad(v: usize) -> usize { if (v < usize(9)) { v + usize(1) } else { usize(3) } }
fn put(r: ref<write,usize>, v: usize) -> unit { store(r, v) }
fn get(r: ref<read,usize>) -> usize { read(r) }
fn f(x: usize, y: usize, u: U) -> usize {
  let xs = Array<usize,4>{usize(1),usize(2),usize(3),usize(4)};
  let s1 = if (x < usize(0)) { S::B(y) } else { S::A };
  let v3 = match s1 { A => { usize(0) }, B(w2) => { w2 }, };
  let s4 = S::B(usize(3));
  let v6 = match s4 { A => { usize(9) }, B(w5) => { w5 }, };
  let v7 = if (x < usize(9)) { usize(3) } else { return usize(2); };
  let v9 = if (v7 > usize(4)) { let t8 = v7 + usize(2); t8 } else { usize(0) };
  if (v3 < usize(3)) { loan_write(v6) { |r| store(r, v3) } } else { unit };
  let s10 = if (x < usize(9)) { S::B(usize(1)) } else { S::B(v3) };
  let v12 = match s10 { A => { usize(20) }, B(w11) => { w11 }, };
  let z13 = loan_read(xs) { |q| read(element(array_span(q), v6)) };
  z13
}
fn main() -> unit { let r0 = f(usize(0), usize(9), U::D); assert(r0 == usize(1)); let r1 = f(usize(18446744073709551615), usize(0), U::D); assert(r1 == usize(2)); let r2 = f(usize(9), usize(2), U::D); assert(r2 == usize(2)); let r3 = f(usize(130), usize(5), U::C); assert(r3 == usize(2)); let r4 = f(usize(156), usize(0), U::D); assert(r4 == usize(2)); let r5 = f(usize(201), usize(101), U::D); assert(r5 == usize(2)); let r6 = f(usize(212), usize(0), U::D); assert(r6 == usize(2)); unit }
