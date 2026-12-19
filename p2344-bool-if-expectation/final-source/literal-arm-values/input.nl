fn main() -> unit { let a = if (true) { u8(19) } else { u8(43) }; let b = if (false) { u8(61) } else { u8(97) }; assert(a == u8(19)); assert(b == u8(97)); unit }
