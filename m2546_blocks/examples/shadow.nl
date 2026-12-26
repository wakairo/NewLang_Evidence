fn main() -> unit { let a = u8(1); let t = u8(9); let x = { let t = a + a; t + a } + t; assert(x == u8(12)) }
