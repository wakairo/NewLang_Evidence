fn s(a: ref<write, Array<u8, 3>>, i: usize) -> u8 { let t = array_span(a); if (i < usize(3)) { read(element(t, i)) } else { u8(0) } }
fn main() -> unit { let p = Array<u8, 3>{u8(1), u8(2), u8(3)}; let q = Array<u8, 3>{u8(4), u8(5), u8(6)};  unit }
