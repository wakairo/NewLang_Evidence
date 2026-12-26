fn f(e: ref<read,Option<HeapArray<u8>>>) -> u8 { match e { None => { u8(0) }, Some(v) => { u8(1) }, } } fn main() -> unit { unit }
