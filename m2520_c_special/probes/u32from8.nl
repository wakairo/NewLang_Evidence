fn f(a: u8, b: u8, c: u8, d: u8) -> u32 { let w = u32(a); let x = u32(b) << usize(8); let y = u32(c) << usize(16); let z = u32(d) << usize(24); let p = w + x; let q = p + y; q + z }
fn main() -> unit { unit }
