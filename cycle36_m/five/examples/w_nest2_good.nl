unchecked extern(c) fn h() -> u8;
struct S { a: u8, b: u8 }
fn f(a: ref<write,u8>, b: ref<write,u8>) -> u8 { store(a, u8(1)); store(b, u8(100)); read(a) }
fn g(p: ref<write,u8>) -> u8 { f(p, p) }
fn k(p: ref<write,u8>, q: ref<write,u8>) -> u8 { f(p, q) }
export(c) fn go(a: u8, c: bool) -> u8 { let v = u8(3); let o = loan_write(v) { |w| k(w, w) }; o + u8(155) }
