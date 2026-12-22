sum S { A, B(i8) }
fn f(x: i8) -> i8 { if (x < i8(9)) { let s = S::B(x); match s { A => { i8(0) }, B(v) => { v + i8(1) } } } else { i8(10) } }
fn main() -> unit { let q1 = f(i8(3)); assert(q1 == i8(4)); let q2 = f(i8(100)); assert(q2 == i8(10)); unit }
