fn f(s: span<read,u32>, x: u32) -> usize { loop (lo = usize(0), hi = len(s)) { if (lo < hi) { let mid = lo + { hi - lo } / usize(2); if (read(element(s, mid)) < x) { continue(mid + usize(1), hi); } else { continue(lo, mid); } } else { break lo; } } }
fn main() -> unit { let a = Array<u32,3>{u32(1), u32(4), u32(9)}; let n = loan_read(a) { |r| f(array_span(r), u32(4)) }; assert(n == usize(1)); }
