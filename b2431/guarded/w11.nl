fn wire(p: usize) -> usize { if (p < usize(10)) { let k = p; let q = k + usize(1); q } else { p } }
fn main() -> unit { let size = wire(usize(5)); assert(size == usize(6)); unit }
