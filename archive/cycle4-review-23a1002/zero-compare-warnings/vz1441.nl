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
  let s1 = if (x <= x) { S::B(usize(3)) } else { S::B(usize(4)) };
  let v3 = match s1 { A => { usize(5) }, B(w2) => { w2 }, };
  let p4 = P { a: y, b: v3 };
  let v6 = if (x <= usize(1)) { let t5 = usize(100) / v3; t5 } else { return usize(3); };
  let s7 = S::B(usize(3));
  let v9 = match s7 { A => { usize(20) }, B(w8) => { w8 }, };
  let v10 = cl(x);
  loan_write(p4@b) { |r| store(r, usize(2)) };
  let s11 = if (x < usize(0)) { S::B(usize(0)) } else { S::B(usize(20)) };
  let v13 = match s11 { A => { usize(9) }, B(w12) => { w12 }, };
  loan_write(p4@b) { |r| store(r, usize(1)) };
  let v14 = cz(v13);
  let z15 = loan_read(xs) { |q| read(element(array_span(q), x)) };
  z15
}
fn main() -> unit { let r0 = f(usize(0), usize(9), U::D); assert(r0 == usize(1)); let r1 = f(usize(18446744073709551615), usize(10), U::C); assert(r1 == usize(3)); let r2 = f(usize(9), usize(9), U::C); assert(r2 == usize(3)); let r3 = f(usize(72), usize(18446744073709551615), U::C); assert(r3 == usize(3)); let r4 = f(usize(176), usize(1), U::C); assert(r4 == usize(3)); let r5 = f(usize(18), usize(18446744073709551615), U::D); assert(r5 == usize(3)); let r6 = f(usize(185), usize(101), U::D); assert(r6 == usize(3)); unit }
