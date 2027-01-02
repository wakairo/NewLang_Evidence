export(c) fn go(x: u8, c: bool, o: Option<u8>) -> u8 { let y = u8(1); let k = if (c) { u8(9) } else { u8(100) }; match o { None => { u8(0) }, Some(y) => { k + y }, } }
fn main() -> unit { unit }
