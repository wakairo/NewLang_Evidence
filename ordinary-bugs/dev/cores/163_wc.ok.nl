fn printable(t: ref<read,Array<u8,256>>, c: usize, single: bool) -> u8 {
    if (c < usize(256)) { read(element(array_span(t), c)) } else { u8(0) }
}
fn main() -> unit { unit }
