fn inner(a: usize) -> usize { loop (j = usize(0)) { if (j < usize(2)) { continue(j + usize(1)); } else { break j; } } }
fn main() -> unit { let n = loop (i = usize(0), t = usize(0)) { if (i < usize(3)) { let k = inner(i); continue(i + usize(1), k); } else { break t; } }; assert(n == usize(2)); unit }
