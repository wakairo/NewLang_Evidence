struct S { a: u8, b: u8 }
fn f(a: ref<write,u8>) -> u8 { store(a, u8(1)); read(a) }

export(c) fn go(i: usize, c: bool) -> u8 { let t = Array<u8,2>{u8(1), u8(2)}; let o = loan_write(t) { |w| let s = array_span(w); if (i < len(s)) { f(element(s, i)) } else { u8(0) } }; let v = loan_read(t) { |w| read(element(array_span(w), usize(0))) }; if (v <= u8(2)) { v + u8(253) } else { u8(0) } }
