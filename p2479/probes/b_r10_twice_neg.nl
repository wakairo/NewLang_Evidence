fn relay(g: OneBacking) -> OneBacking { g }
fn main() -> unit { let g = match try_allocate_one<u8>() { None => { return unit; }, Some(p) => { p }, }; let h = relay(g); let k = relay(g); let OneBacking { allocation, raw } = h; deallocate(allocation, raw) }
