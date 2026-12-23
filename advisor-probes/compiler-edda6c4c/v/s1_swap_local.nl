fn main() -> unit { let a = u8(1); let b = u8(2); loan_write(a) { |r| loan_write(b) { |s| swap(r, s) } }; assert(a == u8(2)); assert(b == u8(1)); unit }
