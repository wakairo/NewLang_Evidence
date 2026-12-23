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
  let s1 = if (y < usize(0)) { S::B(y) } else { S::A };
  let v3 = match s1 { A => { usize(3) }, B(w2) => { w2 }, };
  let v4 = usize(16) % v3;
  let s5 = if (x == usize(3)) { S::B(y) } else { S::B(v4) };
  let v7 = match s5 { A => { usize(2) }, B(w6) => { w6 }, };
  if (v7 < usize(0)) { loan_write(v7) { |r| put(r, usize(9)) } } else { unit };
  if (v4 < usize(5)) { loan_write(v3) { |r| put(r, y) } } else { unit };
  let s8 = S::B(usize(1));
  let v10 = match s8 { A => { usize(3) }, B(w9) => { w9 }, };
  let p11 = P { a: v4, b: usize(5) };
  let v12 = p11@b;
  let z13 = usize(16) % v10;
  z13
}
fn main() -> unit { let r0 = f(usize(0), usize(101), U::D); assert(r0 == usize(0)); let r1 = f(usize(18446744073709551615), usize(0), U::D); assert(r1 == usize(0)); let r2 = f(usize(9), usize(18446744073709551615), U::D); assert(r2 == usize(0)); let r3 = f(usize(174), usize(10), U::C); assert(r3 == usize(0)); let r4 = f(usize(264), usize(1), U::C); assert(r4 == usize(0)); let r5 = f(usize(34), usize(18446744073709551615), U::C); assert(r5 == usize(0)); let r6 = f(usize(114), usize(1), U::C); assert(r6 == usize(0)); unit }
