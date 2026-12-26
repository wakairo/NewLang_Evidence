struct Hdr { name: usize, name_len: usize }
fn set(h: span<write,Hdr>, i: usize) -> unit { if (i < len(h)) { store(element(h, i)@name, usize(1)); } else { unit } }
fn main() -> unit { unit }
