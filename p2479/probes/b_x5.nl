fn f(d: Allocation) -> Allocation { let g = match try_allocate_one<u16>() { None => { return d; }, Some(p) => { p }, }; let OneBacking { allocation, raw } = g; deallocate(allocation, raw); d }
fn main() -> unit { let h = match try_allocate_one<u32>() { None => { return unit; }, Some(p) => { p }, }; let OneBacking { allocation, raw } = h; deallocate(f(allocation), raw) }
