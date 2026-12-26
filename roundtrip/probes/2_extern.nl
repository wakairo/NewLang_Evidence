extern(c) fn clr_new() -> Option<HeapArray<u8>>;
fn main() -> unit { match clr_new() { None => { unit }, Some(b) => { release_heap(b) }, } }
