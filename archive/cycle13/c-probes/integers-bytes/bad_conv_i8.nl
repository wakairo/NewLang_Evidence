fn f(now: usize, n: usize) -> i8 { if (n <= usize(128)) { if (now <= n) { i8(now) } else { i8(0) } } else { i8(0) } }
fn main() -> unit { let x = f(usize(7), usize(9)); assert(x == i8(7)); }
