struct T { x: u8, y: u8, z: u8 }
fn f(a: usize, b: usize) -> u8 { match try_allocate_one<T>() { None => { u8(0) }, Some(g) => { let OneBacking { allocation, raw } = g; if (a < usize(3)) { unit } else { deallocate(allocation, raw); return u8(9); }; loan_read(raw) { |s| if (a == b) { copy_raw_bytes(s, b, s, b, usize(1)); unit } else { unit } }; deallocate(allocation, raw); u8(1) }, } }
fn main() -> unit { let r = f(usize(3), usize(0)); unit }
