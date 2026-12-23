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
  let s1 = if (y == usize(3)) { S::B(usize(3)) } else { S::B(usize(0)) };
  let v3 = match s1 { A => { usize(20) }, B(w2) => { w2 }, };
  let v4 = if (x < usize(2)) { y } else { usize(16) % x };
  let s5 = S::B(usize(20));
  let v7 = match s5 { A => { usize(3) }, B(w6) => { w6 }, };
  let v8 = if (x < usize(20)) { usize(9) } else { return usize(3); };
  let v9 = cl(v7);
  let s10 = S::B(v8);
  let v12 = match s10 { A => { usize(1) }, B(w11) => { w11 }, };
  let v13 = if (v12 < usize(3)) { v8 + usize(1) } else { return usize(1); };
  let p14 = P { a: x, b: x };
  let p15 = if (x < usize(0)) { p14 } else { p14 };
  let z16 = x + usize(1);
  z16
}
fn main() -> unit { let r0 = f(usize(0), usize(10), U::C); assert(r0 == usize(1)); let r1 = f(usize(18446744073709551615), usize(9), U::C); assert(r1 == usize(3)); let r2 = f(usize(9), usize(2), U::D); assert(r2 == usize(1)); let r3 = f(usize(75), usize(0), U::D); assert(r3 == usize(3)); let r4 = f(usize(26), usize(0), U::D); assert(r4 == usize(3)); let r5 = f(usize(214), usize(3), U::C); assert(r5 == usize(3)); let r6 = f(usize(14), usize(101), U::D); assert(r6 == usize(1)); unit }
