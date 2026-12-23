fn f(x: u8) -> u8 { let v = x; loan_write(v) { |r| store(r, v) }; v }
fn main() -> unit { let a = f(u8(5)); assert(a == u8(5)); unit }
