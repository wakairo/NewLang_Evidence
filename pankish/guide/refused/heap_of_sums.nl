// HEAP-ARRAY-ELEMENT
fn z() -> unit { match try_heap_array<Door>(usize(1)) { None => { unit }, Some(h) => { release_heap(h) }, } }
