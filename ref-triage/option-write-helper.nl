fn use(r: ref<write,Option<u8>>) -> Option<u8> { replace(r, Option<u8>::None) }
fn main() -> unit { let x = Option<u8>::Some(u8(5)); let y = loan_write(x) { |r| use(r) }; y; unit }
