struct P { a: usize, b: usize }
fn f(p: P) -> usize { assert(p@a < usize(9)); p@a + usize(1) }
fn main() -> unit { let q = f(P { a: usize(3), b: usize(3) }); assert(q == usize(4)); unit }
