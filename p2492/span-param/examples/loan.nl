fn f(a: span<read,u8>, b: span<read,u8>) -> u8 { loan_write(a) { |w| store(w, b) }; u8(0) }
fn main() -> unit { unit }
