fn use(r: ref<read,Array<u8,3>>) -> u8 { read(element(array_span(r), usize(1))) }
fn main() -> unit { let x = Array<u8,3>{u8(5), u8(7), u8(11)}; let y = loan_read(x) { |r| use(r) }; y; unit }
