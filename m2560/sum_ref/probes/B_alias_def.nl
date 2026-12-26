fn f(e: ref<write,Option<u8>>, g: ref<write,Option<u8>>) -> u8 { match e { None => { u8(0) }, Some(v) => { store(g, Option<u8>::None); read(v) }, } } fn main() -> unit { unit }
