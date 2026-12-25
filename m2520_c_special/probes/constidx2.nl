fn f(t: ref<read,Array<u8,256>>, x: u32) -> u8 { let r = x % u32(256); read(element(array_span(t), usize(r))) }
fn main() -> unit { unit }
