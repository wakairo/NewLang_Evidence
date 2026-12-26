fn f(n: usize) -> usize { loop (i = usize(0)) { if (i < n) { let z = loop (j = usize(0)) { if (j < i) { continue(j + usize(1)); } else { break j; } }; continue(i + usize(1)); } else { break i; } } }
fn main() -> unit { unit }
