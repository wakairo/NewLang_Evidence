fn set(a: ref<write,Array<u8,5>>, i: usize) -> unit { if (i < usize(6)) { store(element(array_span(a), i), u8(0)); unit } else { unit } }
fn main() -> unit { unit }
