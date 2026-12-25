fn f(t: ref<read,Array<u8,256>>, b: u8) -> u8 { read(element(array_span(t), usize(b))) }
fn main() -> unit { unit }
