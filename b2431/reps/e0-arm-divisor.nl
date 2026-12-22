sum Y { No, Yes }
fn half(n: u8, d: u8) -> u8 { let s = if (d == u8(0)) { Y::Yes } else { Y::No }; match s { Yes => { n }, No => { n / d } } }
fn main() -> unit { let a = half(u8(6), u8(2)); let b = half(u8(6), u8(0)); assert(a == u8(3)); assert(b == u8(6)); unit }
