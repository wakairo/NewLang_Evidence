fn count(a: ref<read,Array<u8,4>>, k: u8) -> usize { let v = array_span(a); loop (i = usize(0), n = usize(0)) { if (i < len(v)) { let m = if (read(element(v, i)) == k) { n + usize(1) } else { n }; continue(i + usize(1), m); } else { break n; } } }
fn main() -> unit { let a = Array<u8,4>{u8(1),u8(2),u8(1),u8(4)}; let z = loan_read(a) { |r| count(r, u8(1)) }; assert(z == usize(2)); unit }
