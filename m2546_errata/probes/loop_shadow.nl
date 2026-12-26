fn main() -> unit { let a = u8(1); let b = u8(2); loop (a = b, b = a) { assert(b == u8(1)); break unit; } }
