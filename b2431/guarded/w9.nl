fn wire(k: u8, p: usize) -> usize { if (p < usize(10)) { let q = p + usize(1); q } else { p } }
fn main() -> unit { let size = wire(u8(0), usize(5)); assert(size == usize(6)); unit }
