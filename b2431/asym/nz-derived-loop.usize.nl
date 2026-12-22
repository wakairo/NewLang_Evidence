fn f(x: usize) -> usize { loop (n = usize(0)) { if (n < usize(2)) { continue(n + usize(1)); } else { if (x > usize(0) && x < usize(9)) { let d = x + usize(1); let a = usize(16) / d; break a; } else { break usize(4); } } } }
fn main() -> unit { let q = f(usize(3)); assert(q == usize(4)); unit }
