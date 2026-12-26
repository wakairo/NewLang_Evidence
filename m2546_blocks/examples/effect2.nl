fn main() -> unit { let a = u8(1); let x = loan_write(a) { |w| { { store(w, u8(5)); read(w) } * u8(10) } + read(w) }; assert(x == u8(55)) }
