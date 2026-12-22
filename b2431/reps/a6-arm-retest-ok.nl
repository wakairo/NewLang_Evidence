sum Y { No, Yes }
fn f(x: u8) -> u8 { let s = if (x < u8(10)) { Y::Yes } else { Y::No }; match s { No => { u8(0) }, Yes => { if (x < u8(10)) { x + u8(246) } else { u8(0) } } } }
fn main() -> unit { let a = f(u8(3)); let b = f(u8(200)); assert(a == u8(249)); assert(b == u8(0)); unit }
