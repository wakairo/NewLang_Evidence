sum S { Num(u8), Text, }
fn step(s: S, i: u8) -> S { match s { Num(n) => { S::Text }, Text => { S::Num(i) }, } }
fn main() -> unit { let r = loop (i = u8(0), s = S::Text) { if (i < u8(5)) { continue(i + u8(1), step(s, i)); } else { break s; } }; unit }
