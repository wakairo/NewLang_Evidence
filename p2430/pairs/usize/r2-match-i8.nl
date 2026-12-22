sum S { A, B(i8) }
fn f(s: S) -> i8 { let i = match s { A => { i8(3) }, B(v) => { i8(4) } }; i + i8(1) }
fn main() -> unit { let q1 = f(S::A); assert(q1 == i8(4)); unit }
