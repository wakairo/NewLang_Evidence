fn f(d: OneBacking, n: u8) -> OneBacking { if (n == u8(1)) { return d; } else { unit }; d }
fn main() -> unit { let h = match try_allocate_one<u32>() { None => { return unit; }, Some(p) => { p }, }; let k = f(h, u8(2)); let OneBacking { allocation, raw } = k; deallocate(allocation, raw) }
