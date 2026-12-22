sum Pick { Yes(u32), No, }
fn f(i: u32, n: u32) -> u32 { let p = if (i < n) { Pick::Yes(i) } else { Pick::No }; match p { Yes(v) => { v + u32(1) }, No => { u32(0) }, } }
fn main() -> unit { assert(f(u32(3), u32(9)) == u32(4)); unit }
