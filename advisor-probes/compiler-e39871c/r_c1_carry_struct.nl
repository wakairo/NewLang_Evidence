struct S { n: u8, t: u8 }
fn main() -> unit { let r = loop (i = u8(0), s = S { n: u8(0), t: u8(1) }) { if (i < u8(5)) { let q = s; continue(i + u8(1), S { n: i, t: q@t }); } else { break s; } }; assert(r@n == u8(4)); unit }
