fn f(o: Option<u8>) -> u8 { match o { None => { u8(3) }, Some(v) => { v } } }
fn main() -> unit { let a = f(Option<u8>::None); let b = f(Option<u8>::Some(u8(9))); assert(a == u8(3)); assert(b == u8(9)); unit }
