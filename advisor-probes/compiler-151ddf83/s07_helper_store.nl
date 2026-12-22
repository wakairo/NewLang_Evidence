fn put(w: ref<write,u8>, x: u8) -> unit { store(w, x) }
fn f(x: u8) -> u8 { let a = u8(1); let u = loan_write(a) { |w| put(w, x) }; a + u8(1) }
fn main() -> unit { let z = f(u8(3)); unit }
