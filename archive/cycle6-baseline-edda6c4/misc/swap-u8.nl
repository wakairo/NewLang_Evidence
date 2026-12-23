fn main() -> unit { let a = u8(1); let b = u8(2); loan_write(a) { |x| loan_write(b) { |y| swap(x, y) } }; assert(a == u8(2)); unit }
