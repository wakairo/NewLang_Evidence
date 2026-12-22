fn f(x: u8) -> u8 { let v = x; let o = loan_write(v) { |r| replace(r, v) }; v } fn main() -> unit { let q = f(u8(3)); assert(q == u8(3)); unit }
