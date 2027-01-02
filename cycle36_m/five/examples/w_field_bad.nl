unchecked extern(c) fn h() -> u8;
struct S { a: u8, b: u8 }
fn f(s: ref<write,S>, x: ref<write,u8>) -> u8 { store(x, u8(200)); read(s@a) }
export(c) fn go(a: u8, c: bool) -> u8 { let v = S { a: u8(3), b: u8(5) }; let o = loan_write(v) { |w| let k = read(w@a); f(w, w@a) }; let z = v; if (z@b == u8(5)) { z@a + u8(56) } else { u8(0) } }
