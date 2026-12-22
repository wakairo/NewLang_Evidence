sum P { Yes(u8), No, }
fn f(i: u8) -> u8 { if (i < u8(10)) { let p = P::Yes(i); match p { Yes(v) => { v + u8(1) }, No => { u8(0) }, } } else { u8(0) } }
fn main() -> unit { let z = f(u8(3)); assert(z == u8(4)); unit }
