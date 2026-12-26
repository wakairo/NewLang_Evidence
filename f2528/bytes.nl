struct P { a: byte, n: u8 }
export(c) fn rt(x: u8) -> u8 { u8(byte(x)) }
export(c) fn tob(x: u8) -> byte { byte(x) }
export(c) fn fromb(b: byte) -> u8 { u8(b) }
export(c) fn idx(b: byte, nonnull t: ref<read,Array<u8,256>>) -> u8 { read(element(array_span(t), usize(u8(b)))) }
export(c) fn sum(nonnull s: span<read,byte>) -> u32 { loop (i = usize(0), a = u32(0)) { if (i < len(s)) { let v = u32(u8(read(element(s, i)))); if (a < u32(1000000)) { continue(i + usize(1), a + v); } else { break a; } } else { break a; } } }
export(c) fn low(b: byte, nonnull t: ref<read,Array<u8,16>>) -> u8 { let n = u8(b); let m = n % u8(16); read(element(array_span(t), usize(m))) }
export(c) fn arm(c: bool, b: byte, x: u8) -> byte { let p = P { a: if (c) { b } else { byte(x) }, n: u8(b) }; if (p@n < x) { p@a } else { byte(p@n) } }
export(c) fn put(nonnull s: span<write,byte>, x: u16) -> unit { if (x <= u16(255)) { if (usize(0) < len(s)) { store(element(s, usize(0)), byte(u8(x))) } else { unit } } else { unit } }
export(c) fn less(b: byte, c: byte, nonnull t: span<read,u8>) -> u8 { let x = u8(b); let y = u8(c); if (usize(y) < len(t)) { if (x <= y) { read(element(t, usize(u8(byte(x))))) } else { u8(0) } } else { u8(1) } }
