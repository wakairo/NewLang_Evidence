fn relay(g: OneBacking) -> OneBacking { g }
fn main() -> unit { let g = match try_allocate_one<usize>() { None => { return unit; }, Some(p) => { p }, }; let OneBacking { allocation, raw } = relay(relay(g)); deallocate(allocation, raw) }
