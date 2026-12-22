fn f(x: u8) -> u8 { let v = x; loan_read(v) { |r| read(r) + v - v } } fn main() -> unit { let q = f(u8(3)); assert(q == u8(3)); unit }
