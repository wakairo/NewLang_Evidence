struct P { a: u8, b: u8 } fn f(x: u8) -> u8 { let p = P { a: x, b: x }; loan_write(p@a) { |r| store(r, p@a) }; p@a } fn main() -> unit { let q = f(u8(3)); assert(q == u8(3)); unit }
