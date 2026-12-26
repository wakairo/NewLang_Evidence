fn g(r: ref<read,u8>) -> u8 { read(r) } fn h(s: span<read,u8>) -> u8 { if (usize(2) < len(s)) { g(element(s, usize(2))) } else { u8(0) } } fn main() -> unit { unit }
