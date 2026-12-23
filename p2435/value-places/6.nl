sum O { N, V(u8) }
fn f(x: u8, o: O) -> u8 { let v = x; loan_write(v) { |r| store(r, v) }; v }
fn main() -> unit { let a = f(u8(5), O::N); assert(a == u8(5)); unit }
