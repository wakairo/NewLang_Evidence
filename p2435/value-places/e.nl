sum Y { No, Yes }
fn wide(n: u8) -> u8 { let s = if (n < u8(200)) { Y::Yes } else { Y::No }; match s { No => { u8(0) }, Yes => { n + u8(50) } } }
fn main() -> unit { let a = wide(u8(230)); assert(a == u8(0)); unit }
