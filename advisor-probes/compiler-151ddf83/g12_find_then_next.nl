sum Found { At(usize), Missing, }
fn find(a: ref<read,Array<u8,8>>, k: u8) -> Found { let v = array_span(a); loop (i = usize(0)) { if (i < len(v)) { if (read(element(v, i)) == k) { break Found::At(i); } else { continue(i + usize(1)); } } else { break Found::Missing; } } }
fn after(a: ref<read,Array<u8,8>>, k: u8) -> usize { match find(a, k) { At(i) => { i + usize(1) }, Missing => { usize(0) }, } }
fn main() -> unit { let a = Array<u8,8>{u8(1),u8(2),u8(3),u8(4),u8(5),u8(6),u8(7),u8(8)}; let z = loan_read(a) { |r| after(r, u8(4)) }; assert(z == usize(4)); unit }
