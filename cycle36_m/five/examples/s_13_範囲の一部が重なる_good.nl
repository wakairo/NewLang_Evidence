unchecked extern(c) fn h() -> u8;
unchecked extern(c) fn hb() -> bool;
fn f(w: span<write,u8>, r: span<read,u8>) -> unit { if (usize(0) < len(w)) { if (usize(0) < len(r)) { store(element(w, usize(0)), read(element(r, usize(0)))) } else { unit } } else { unit } }
export(c) fn go(a: u8, c: bool) -> u8 { let v = Array<u8,4>{u8(1),u8(2),u8(3),u8(4)}; loan_write(v) { |w| let s = array_span(w); f(subspan(s, usize(0), usize(3)), subspan(s, usize(1), usize(3))); read(element(s, usize(3))) } }
