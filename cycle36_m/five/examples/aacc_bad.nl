unchecked extern(c) fn h() -> u8;
unchecked extern(c) fn hb() -> bool;
fn f(a: ref<write,u8>, c: ref<write,u8>) -> u8 { store(a, h()); store(a, h()); store(c, h()); h() }
export(c) fn go(a: u8, c: bool) -> u8 { let v = u8(1); let u = u8(3); let o = loan_write(v) { |w| loan_write(u) { |x| f(w, x) } }; if (o <= u8(7)) { o + u8(249) } else { u8(0) } }
