fn first(s: Option<span<read,u8>>) -> u8 { match s { None => { u8(0) }, Some(v) => { if (usize(0) < len(v)) { read(element(v, usize(0))) } else { u8(0) } }, } }
fn main() -> unit { unit }
