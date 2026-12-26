fn f(e: ref<read,Option<u8>>) -> u8 { match e { None => { u8(0) }, Some(v) => { read(v) }, } } fn main() -> unit { let a = Option<u8>::Some(u8(3)); let x = loan_write(a) { |w| f(w) }; unit }
