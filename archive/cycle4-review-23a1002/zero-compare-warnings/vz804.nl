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
  let s1 = if (y < usize(0)) { S::B(usize(2)) } else { S::B(x) };
  let v3 = match s1 { A => { usize(3) }, B(w2) => { w2 }, };
  let v5 = if (x == usize(3)) { y } else { return usize(9); };
  let v6 = id(y);
  let s7 = if (v6 < usize(2)) { S::B(usize(0)) } else { S::B(v6) };
  let v9 = match s7 { A => { usize(1) }, B(w8) => { w8 }, };
  let v10 = if (x < usize(20)) { v3 } else { v6 };
  let z11 = loan_read(xs) { |q| read(element(array_span(q), x)) };
  z11
}
fn main() -> unit { let r0 = f(usize(0), usize(18446744073709551615), U::C); assert(r0 == usize(9)); let r1 = f(usize(18446744073709551615), usize(0), U::C); assert(r1 == usize(9)); let r2 = f(usize(9), usize(18446744073709551615), U::D); assert(r2 == usize(9)); let r3 = f(usize(113), usize(3), U::C); assert(r3 == usize(9)); let r4 = f(usize(27), usize(21), U::C); assert(r4 == usize(9)); let r5 = f(usize(208), usize(1), U::C); assert(r5 == usize(9)); let r6 = f(usize(133), usize(10), U::C); assert(r6 == usize(9)); unit }
