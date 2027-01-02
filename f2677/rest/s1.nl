fn f(a: u8, o: Option<u8>) -> u8 { match o { None => { u8(0) }, Some(a) => { a + u8(100) }, } }
export(c) fn go(x: u8) -> u8 { f(u8(1), Option<u8>::Some(x)) }
fn main() -> unit { unit }
