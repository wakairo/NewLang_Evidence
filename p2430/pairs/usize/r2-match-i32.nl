sum S { A, B(i32) }
fn f(s: S) -> i32 { let i = match s { A => { i32(3) }, B(v) => { i32(4) } }; i + i32(1) }
fn main() -> unit { let q1 = f(S::A); assert(q1 == i32(4)); unit }
