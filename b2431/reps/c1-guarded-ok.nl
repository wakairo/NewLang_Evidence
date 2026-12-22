fn wire(p: usize) -> usize { let k = p; if (k < usize(10)) { let q = k + usize(1); q } else { p } }
fn main() -> unit { let size = wire(usize(5)); assert(size == usize(6)); unit }
