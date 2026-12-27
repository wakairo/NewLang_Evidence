fn even(n: usize) -> bool { if (n == usize(0)) { true } else { odd(n - usize(1)) } }
fn odd(n: usize) -> bool { if (n == usize(0)) { false } else { even(n - usize(1)) } }
fn rep(k: usize) -> unit { loop (i = usize(0)) { if (i < k) { let r = even(usize(900)); assert(r); continue(i + usize(1)); } else { return unit; } } }
fn main() -> unit { rep(usize(300000)); unit }
