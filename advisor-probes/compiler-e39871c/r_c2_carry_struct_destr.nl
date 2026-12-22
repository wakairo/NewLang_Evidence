struct S { n: u8, t: u8 }
fn step(s: S, i: u8) -> S { S { n: i, t: s@t } }
fn main() -> unit { let r = loop (i = u8(0), s = S { n: u8(0), t: u8(1) }) { if (i < u8(5)) { continue(i + u8(1), step(s, i)); } else { break s; } }; assert(r@n == u8(4)); unit }
