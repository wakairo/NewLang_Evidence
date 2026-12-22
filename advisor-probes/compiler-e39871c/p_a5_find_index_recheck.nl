sum Found { At(usize), Missing, }
fn find(a: ref<read,Array<u8,8>>, k: u8) -> Found {
    let v = array_span(a);
    loop (i = usize(0)) { if (i < len(v)) { if (read(element(v, i)) == k) { break Found::At(i); } else { continue(i + usize(1)); } } else { break Found::Missing; } }
}
fn main() -> unit {
    let a = Array<u8,8>{u8(1),u8(200),u8(3),u8(150),u8(5),u8(6),u8(255),u8(8)};
    let z = loan_read(a) { |r| match find(r, u8(150)) { At(i) => { if (i < len(array_span(r))) { read(element(array_span(r), i)) } else { u8(0) } }, Missing => { u8(0) }, } };
    assert(z == u8(150)); unit
}
