// EMIT ACCEPTED
fn w(n: u32) -> Option<u8> { if (n <= u32(255)) { let c = u8(n); Option<u8>::Some(c) } else { Option<u8>::None } }
export(c) fn z(n: u32) -> u8 { match w(n) { None => { u8(0) }, Some(x) => { x }, } }
