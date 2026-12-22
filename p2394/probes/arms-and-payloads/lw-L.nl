fn work(n: u8) -> u8 { let a = u8(5); let x = loop (i = n) { let v = loan_write(a) { |r| replace(r, u8(5)) }; if (i < v) { continue(i + u8(1)); } else { break i; } }; x }
fn main() -> unit { let r = work(u8(1)); assert(r == u8(5)); unit }
