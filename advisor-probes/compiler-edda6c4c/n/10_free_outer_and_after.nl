fn f(n: usize) -> unit { let d0 = lifetime_domain(); loop (i = usize(0)) { if (i < n) { finalize_domain(d0); continue(i + usize(1)); } else { break unit; } }; finalize_domain(d0); unit }
fn main() -> unit { f(usize(3)); unit }
