sum Pick { Yes(u8), No, }
fn f(i: u8) -> u8 { let p = if (i < u8(10)) { Pick::Yes(i) } else { Pick::No }; match p { Yes(v) => { v + u8(1) }, No => { u8(0) }, } }
fn main() -> unit { assert(f(u8(3)) == u8(4)); unit }
