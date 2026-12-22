sum Y { No, Yes }
fn wide(n: u16) -> u8 { let s = if (n < u16(256)) { Y::Yes } else { Y::No }; match s { No => { u8(0) }, Yes => { u8(n) } } }
fn main() -> unit { let a = wide(u16(300)); assert(a == u8(0)); unit }
