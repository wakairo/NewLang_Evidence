fn work(n: u8) -> u8 { let g = u8(7); loan_read(g) { |o| let k = read(o); assert(k == u8(7)); let a = u8(5); loop (i = n) { let v = loan_read(a) { |r| read(r) }; if (i < v) { continue(i + u8(1)); } else { break i; } } } }
fn main() -> unit { let r = work(u8(1)); assert(r == u8(5)); unit }
