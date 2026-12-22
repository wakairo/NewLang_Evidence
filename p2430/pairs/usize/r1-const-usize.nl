fn f(c: bool) -> usize { let i = if (c) { usize(3) } else { usize(3) }; i + usize(1) }
fn main() -> unit { let q1 = f(true); assert(q1 == usize(4)); unit }
