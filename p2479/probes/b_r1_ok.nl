fn relay(g: OneBacking) -> OneBacking { g }
fn main() -> unit { let g = match try_allocate_one<u8>() { None => { return unit; }, Some(p) => { p }, }; let OneBacking { allocation, raw } = relay(g); deallocate(allocation, raw) }
