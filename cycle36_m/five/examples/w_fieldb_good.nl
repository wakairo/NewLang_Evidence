unchecked extern(c) fn h() -> u8;
struct S { a: u8, b: u8 }
fn f(s: ref<write,S>, x: ref<write,u8>) -> u8 { store(s@a, u8(9)); store(x, u8(200)); read(s@a) }
export(c) fn go(a: u8, c: bool) -> u8 { let v = S { a: u8(3), b: u8(5) }; let o = loan_write(v) { |w| f(w, w@b) }; o + u8(246) }
