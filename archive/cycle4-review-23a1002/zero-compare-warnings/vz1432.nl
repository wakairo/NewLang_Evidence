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
  let v2 = loop (i = usize(0), w1 = x) { if (i < usize(2)) { continue(i + usize(1), usize(1)); } else { break w1; } };
  let v3 = cz(v2);
  if (v3 > v2) { loan_write(v3) { |r| put(r, usize(2)) } } else { unit };
  let s4 = if (x < usize(0)) { S::B(usize(1)) } else { S::B(usize(9)) };
  let v6 = match s4 { A => { usize(1) }, B(w5) => { w5 }, };
  let v8 = match u { C => { let t7 = usize(16) / v3; t7 }, D => { usize(9) / v6 }, };
  let v9 = cz(v8);
  if (x < usize(4)) { loan_write(v9) { |r| store(r, usize(20)) } } else { unit };
  let s10 = S::B(usize(0));
  let v12 = match s10 { A => { usize(4) }, B(w11) => { w11 }, };
  let p13 = P { a: x, b: x };
  let z14 = v8 + usize(1);
  z14
}
fn main() -> unit { let r0 = f(usize(0), usize(10), U::C); assert(r0 == usize(17)); let r1 = f(usize(18446744073709551615), usize(3), U::C); assert(r1 == usize(17)); let r2 = f(usize(9), usize(10), U::C); assert(r2 == usize(17)); let r3 = f(usize(57), usize(101), U::C); assert(r3 == usize(17)); let r4 = f(usize(232), usize(0), U::C); assert(r4 == usize(17)); let r5 = f(usize(179), usize(21), U::D); assert(r5 == usize(2)); let r6 = f(usize(100), usize(0), U::D); assert(r6 == usize(2)); unit }
