fn end(g: OneBacking) -> unit { let OneBacking { allocation, raw } = g; deallocate(allocation, raw) }
fn main() -> unit { let g = match try_allocate_one<u16>() { None => { return unit; }, Some(p) => { p }, }; end(g) }
