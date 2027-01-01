unchecked extern(c) fn c_level(k: u8) -> u8;
fn safe(k: u8) -> u8 { let v = c_level(k); v % u8(8) }
fn told(k: u8) -> u8 { let v = c_level(k); assert(v < u8(8)); v }
fn pick(x: u8) -> u8 {
    let t = Array<u8,8> { u8(2), u8(7), u8(1), u8(8), u8(2), u8(8), u8(1), u8(8) };
    loan_read(t) { |q| read(element(array_span(q), usize(told(x)))) }
}
export(c) fn go(x: u8) -> usize { usize(pick(x)) + usize(told(x)) }
