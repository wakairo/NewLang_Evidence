unchecked extern(c) fn h() -> u8;
unchecked extern(c) fn hb() -> bool;
fn f(a: ref<write,u8>, b: ref<write,u8>, c: ref<read,u8>) -> u8 { store(a, u8(9)); store(b, u8(7)); read(c) }
export(c) fn go(a: u8, c: bool) -> u8 { let v = u8(99); let u = u8(3); let o = loan_write(v) { |w| loan_write(u) { |x| f(w, x, x) } }; o + u8(248) }
