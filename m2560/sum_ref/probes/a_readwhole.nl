fn f(e: ref<write,Option<u8>>) -> u8 { match read(e) { None => { u8(0) }, Some(v) => { v }, } } fn main() -> unit { let a = Option<u8>::Some(u8(3)); let x = loan_write(a) { |w| f(w) }; unit }
