sum S { A, B(usize) }
fn f(s: S) -> usize { let i = match s { A => { usize(3) }, B(v) => { usize(4) } }; i + usize(1) }
fn main() -> unit { let q1 = f(S::A); assert(q1 == usize(4)); unit }
