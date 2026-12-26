struct T { d: HeapArray<u8>, e: i32 }
fn f(o: Option<T>) -> unit { match o { None => { unit }, Some(t) => { let T { d, e } = t; release_heap(d) }, } }
fn main() -> unit { unit }
