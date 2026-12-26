fn main() -> unit { let a = u8(1); let b = u8(2); let x = { loan_read(a) { |r| read(r) } } + { loan_read(b) { |r| read(r) } }; assert(x == u8(3)) }
