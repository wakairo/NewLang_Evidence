fn main() -> unit { let v = u8(1); loan_write(v) { |r| store(r, v + u8(1)) }; assert(v == u8(2)); unit }
