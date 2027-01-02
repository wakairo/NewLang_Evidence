unchecked extern(c) fn h() -> u8;
unchecked extern(c) fn hb() -> bool;
fn f(a: ref<write,u8>, b: ref<read,u8>) -> u8 { store(a, u8(9)); read(b) }
export(c) fn go(a: u8, c: bool) -> u8 { let v = u8(99); let o = loan_write(v) { |w| f(w, w) }; o + u8(200) }
