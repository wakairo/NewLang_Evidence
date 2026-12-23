fn s(a: ref<write, Array<u8, 3>>, b: ref<write, Array<u8, 3>>, i: usize) -> unit { let t = array_span(a); let v = array_span(b); if (i < usize(3)) { let o = read(element(v, i)); store(element(t, i), o); store(element(v, i), u8(9)); unit } else { unit } }
fn main() -> unit { let p = Array<u8, 3>{u8(1), u8(2), u8(3)}; let q = Array<u8, 3>{u8(4), u8(5), u8(6)};  unit }
