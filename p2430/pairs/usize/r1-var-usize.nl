fn f(c: bool) -> usize { let a = usize(3); let i = if (c) { a } else { a }; i + usize(1) }
fn main() -> unit { let q1 = f(true); assert(q1 == usize(4)); unit }
