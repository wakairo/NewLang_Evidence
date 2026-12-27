// EMIT V1-BACKEND-UNSUPPORTED
fn w(n: u32) -> Option<u8> { if (n <= u32(255)) { Option<u8>::Some(u8(n)) } else { Option<u8>::None } }
export(c) fn z(n: u32) -> u8 { match w(n) { None => { u8(0) }, Some(x) => { x }, } }
