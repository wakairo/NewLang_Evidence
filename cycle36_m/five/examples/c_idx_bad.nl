struct S { a: u8, b: u8 }
fn f(a: ref<write,u8>) -> u8 { store(a, u8(1)); read(a) }

export(c) fn go(i: usize, c: bool) -> u8 { let t = Array<u8,2>{u8(1), u8(2)}; let o = loan_write(t) { |w| let s = array_span(w); if (i < len(s)) { f(element(s, i)) } else { u8(0) } }; o + u8(255) }
