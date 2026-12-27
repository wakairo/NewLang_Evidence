fn f(a: span<read,u32>, x: u32) -> usize { loop (lo = usize(0), hi = len(a)) { if (lo < hi && hi <= len(a)) { let mid = lo + { hi - lo } / usize(2); if (read(element(a, mid)) < x) { continue(mid + usize(1), hi); } else { continue(lo, mid); } } else { break lo; } } }
fn main() -> unit { unit }
