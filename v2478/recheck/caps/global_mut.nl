static idx: usize = usize(0);
fn reset() -> unit { store(idx, usize(0)) }
fn main() -> unit { reset(); unit }
