fn main() -> unit { let d = lifetime_domain(); loop (i = usize(0), a = d) { if (i < usize(3)) { continue(i + usize(1), a); } else { finalize_domain(a); break unit; } } }
