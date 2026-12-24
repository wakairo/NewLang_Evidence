fn f(d: Allocation, n: u8) -> Allocation { if (n == u8(1)) { return d; } else { unit }; d }
fn main() -> unit { let h = match try_allocate_one<u32>() { None => { return unit; }, Some(p) => { p }, }; let OneBacking { allocation, raw } = h; deallocate(f(allocation, u8(2)), raw) }
