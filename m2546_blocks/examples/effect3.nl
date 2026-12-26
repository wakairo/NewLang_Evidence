fn main() -> unit { let a = u8(1); let x = loan_write(a) { |w| read(w) + { { store(w, u8(5)); read(w) } * u8(10) } }; assert(x == u8(51)) }
