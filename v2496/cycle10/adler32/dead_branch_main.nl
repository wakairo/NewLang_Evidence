fn f(s: ref<read,Array<u8,3>>) -> u8 { let p = array_span(s); if (len(p) >= usize(4)) { read(element(p, usize(3))) } else { u8(1) } }
fn main() -> unit { unit }
