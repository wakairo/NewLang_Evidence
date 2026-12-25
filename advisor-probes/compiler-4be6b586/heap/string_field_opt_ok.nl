struct Node { name: Option<HeapArray<u8>>, id: u32 }
fn main() -> unit {
let k = Node { name: Option<HeapArray<u8>>::None, id: u32(1) }; let Node { name, id } = k; match name { None => { unit }, Some(b) => { release_heap(b) }, };
 unit }
