fn main() -> unit { let g = match try_allocate_one<u8>() { None => { return unit; }, Some(p) => { p }, }; let OneBacking { allocation, raw } = g; let h = OneBacking { allocation: allocation, raw: raw }; end(h) }
fn end(g: OneBacking) -> unit { let OneBacking { allocation, raw } = g; deallocate(allocation, raw) }
