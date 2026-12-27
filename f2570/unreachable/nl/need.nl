fn need(o: Option<u8>) -> u8 { match o { None => { assert(false); u8(99) }, Some(x) => { x } } }
fn main() -> unit { let r = need(Option<u8>::None); assert(r == u8(99)) }
