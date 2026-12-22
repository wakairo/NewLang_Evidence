fn f(x: i8) -> i8 { loop (n = i8(0)) { if (n < i8(2)) { continue(n + i8(1)); } else { if (x > i8(0) && x < i8(9)) { let d = x + i8(1); let a = i8(16) / d; break a; } else { break i8(4); } } } }
fn main() -> unit { let q = f(i8(3)); assert(q == i8(4)); unit }
