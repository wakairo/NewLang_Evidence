unchecked extern(c) fn h() -> u8;
unchecked extern(c) fn hb() -> bool;
fn f(a: ref<write,u8>, b: ref<write,u8>, c: ref<write,u8>, d: ref<read,u8>) -> u8 { store(a, h()); store(b, h()); store(c, h()); h() }
export(c) fn go(a: u8, c: bool) -> u8 { let v = u8(1); let u = u8(3); let o = loan_write(v) { |w| loan_write(u) { |x| f(w, w, x, x) } }; if (o <= u8(7)) { o + u8(248) } else { u8(0) } }
