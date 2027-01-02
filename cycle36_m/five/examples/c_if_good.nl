struct S { a: u8, b: u8 }
fn f(a: ref<write,u8>) -> u8 { store(a, u8(1)); read(a) }

export(c) fn go(i: usize, c: bool) -> u8 { let x = u8(3); let y = u8(4); let o = loan_write(x) { |w| loan_write(y) { |z| let r = if (c) { w } else { z }; f(r) } }; if (x <= u8(3)) { x + u8(252) } else { u8(0) } }
