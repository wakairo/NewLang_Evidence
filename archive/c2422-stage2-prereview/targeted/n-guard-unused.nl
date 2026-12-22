fn f(a: ref<read,Array<u8,4>>, b: ref<read,Array<u8,8>>, i: usize) -> u8 { if (i < len(array_span(b))) { read(element(array_span(a), i)) } else { u8(0) } }
fn main() -> unit { unit }
