fn f(e: ref<write,Option<u8>>) -> u8 { store(e, Option<u8>::None); u8(1) } fn main() -> unit { let a = Option<u8>::Some(u8(3)); let x = loan_write(a) { |w| f(w) }; unit }
