fn relay(g: OneBacking) -> OneBacking { g }
fn main() -> unit { let OneBacking { allocation, raw } = relay(match try_allocate_one<u16>() { None => { return unit; }, Some(p) => { p }, }); deallocate(allocation, raw) }
