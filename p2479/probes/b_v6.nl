fn coin() -> bool { match try_allocate_one<u8>() { None => { false }, Some(g) => { let OneBacking { allocation, raw } = g; deallocate(allocation, raw); true }, } }
fn main() -> unit { let v = if (coin()) { u16(8) } else { u16(5) }; let g = match try_allocate_one<u16>() { None => { return unit; }, Some(p) => { p }, }; let OneBacking { allocation, raw } = g; deallocate(allocation, raw) }
