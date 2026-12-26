fn main() -> unit { let a = Array<u8,2>{u8(1), u8(2)}; let n = loan_read(a) { |r| { len({ let s = array_span(r); s }) } + usize(1) }; assert(n == usize(3)) }
