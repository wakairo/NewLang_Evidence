fn f(x: usize) -> usize { if (x < usize(0)) { usize(1) } else { usize(2) } }
fn main() -> unit { let r = f(usize(3)); assert(r == usize(2)); unit }
