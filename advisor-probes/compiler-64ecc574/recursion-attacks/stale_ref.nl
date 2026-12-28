struct C { n: usize }
fn grow(c: ref<write,C>, d: u32) -> unit { if (d > u32(0)) { store(c@n, usize(99)); grow(c, d - u32(1)) } else { unit } }
fn use(s: span<read,u8>, c: ref<write,C>, d: u32) -> u8 { if (d > u32(0) && read(c@n) < len(s)) { let i = read(c@n); let z = use(s, c, d - u32(1)); let j = read(c@n); read(element(s, j)) } else { store(c@n, usize(99)); u8(0) } }
fn main() -> unit { unit }
