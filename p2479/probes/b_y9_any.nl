struct L { a: Allocation, s: Storage, n: u8 }
fn f(d: L) -> L { let g = match try_allocate_one<u16>() { None => { return { let L { a, s, n } = d; L { a: a, s: s, n: u8(1) } }; }, Some(p) => { p }, }; let OneBacking { allocation, raw } = g; deallocate(allocation, raw); d }
fn main() -> unit { let h = match try_allocate_one<u32>() { None => { return unit; }, Some(p) => { p }, }; let OneBacking { allocation, raw } = h; let L { a, s, n } = f(L { a: allocation, s: raw, n: u8(4) }); deallocate(a, s) }
