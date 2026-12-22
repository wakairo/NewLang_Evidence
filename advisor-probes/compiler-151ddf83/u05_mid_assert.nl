fn mid(lo: usize, hi: usize) -> usize { if (lo < hi && hi < usize(1000)) { let d = hi - lo; let h = d / usize(2); lo + h } else { lo } }
fn main() -> unit { let z = mid(usize(2), usize(8)); assert(z == usize(5)); unit }
