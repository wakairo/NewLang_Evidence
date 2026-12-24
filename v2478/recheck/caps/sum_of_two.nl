fn at(a: ref<read,Array<u8,8>>, off: usize, i: usize) -> u8 {
    if (off > usize(8)) { return u8(0); } else { unit };
    let left = usize(8) - off;
    if (i >= left) { return u8(0); } else { unit };
    read(element(array_span(a), off + i))
}
fn main() -> unit { unit }
