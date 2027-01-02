fn rel(a: Allocation, r: Storage) -> unit { deallocate(a, r) }
export(c) fn go() -> u8 { match try_allocate_one<u32>() { None => { u8(0) }, Some(g) => { let OneBacking { allocation: m, raw } = g; rel(m, raw); u8(1) }, } }
fn main() -> unit { unit }
