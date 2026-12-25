fn printable(t: ref<read,Array<u8,256>>, c: usize, single: bool) -> u8 {
    if (single) { read(element(array_span(t), c)) } else { u8(0) }
}
fn main() -> unit { unit }
