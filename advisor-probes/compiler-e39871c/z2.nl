fn main() -> unit { let r = loop (i = u8(0), n = u8(0), t = u8(1)) { if (i < u8(5)) { continue(i + u8(1), i, t); } else { break n; } }; assert(r == u8(4)); unit }
