fn main() -> unit { let a = u8(1); let c = true; let x = u8(1) + if (c) { a } else { u8(7) }; assert(x == u8(2)) }
