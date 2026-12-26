fn main() -> unit { let a = u8(1); let x = { { { a + a } + a } + a } + a; assert(x == u8(5)) }
