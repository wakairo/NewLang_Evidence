sum Found { At(usize), Missing, }
fn find(a: ref<read,Array<u8,8>>, k: u8) -> Found { let v = array_span(a); loop (i = usize(0)) { if (i < len(v)) { if (read(element(v, i)) == k) { break Found::At(i); } else { continue(i + usize(1)); } } else { break Found::Missing; } } }
fn get(a: ref<read,Array<u8,8>>, k: u8) -> u8 { match find(a, k) { At(i) => { read(element(array_span(a), i)) }, Missing => { u8(0) }, } }
fn main() -> unit { unit }
