unchecked extern(c) fn h() -> u8;
struct S { a: u8, b: u8 }
fn f(a: ref<write,u8>, b: ref<write,u8>) -> u8 { store(a, u8(1)); store(b, u8(100)); read(a) }
export(c) fn go(a: u8, c: bool) -> u8 { let t = Array<u8,2>{u8(1), u8(2)}; let o = loan_write(t) { |w| let s = array_span(w); f(element(s, usize(1)), element(s, usize(1))) }; o + u8(155) }
