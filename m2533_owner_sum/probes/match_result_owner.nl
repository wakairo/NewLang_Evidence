fn f(o: Option<HeapArray<u8>>, z: HeapArray<u8>) -> HeapArray<u8> { match o { None => { z }, Some(b) => { release_heap(z); b }, } }
fn main() -> unit { unit }
