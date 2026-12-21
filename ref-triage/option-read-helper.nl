fn use(r: ref<read,Option<u8>>) -> Option<u8> { read(r) }
fn main() -> unit { let x = Option<u8>::Some(u8(5)); let y = loan_read(x) { |r| use(r) }; y; unit }
