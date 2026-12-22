fn f(a: ref<read,Array<u8,4>>) -> u32 { let v = array_span(a); loop (i = usize(0), t = u32(0)) { if (i < len(v)) { let e = u32(read(element(v, i))); let n = if (t < u32(1000)) { t + e } else { t }; continue(i + usize(1), n); } else { break t; } } }
fn main() -> unit { let a = Array<u8,4>{u8(1),u8(2),u8(3),u8(4)}; let z = loan_read(a) { |r| f(r) }; assert(z == u32(10)); unit }
