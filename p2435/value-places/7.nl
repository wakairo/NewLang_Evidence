struct S { a: u8 }
fn main() -> unit { let v = u8(1); loan_write(v) { |r| store(r, v) }; assert(v == u8(1)); unit }
