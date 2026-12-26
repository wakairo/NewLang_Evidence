fn f(e: ref<write,Option<u8>>) -> u8 { match e { None => { u8(0) }, Some(v) => { read(v) }, } } fn main() -> unit { unit }
