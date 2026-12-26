fn f(c: bool) -> Option<HeapArray<u8>> { let r = try_heap_array<u8>(usize(4)); if (c) { return r; } else { unit }; match r { None => { unit }, Some(b) => { release_heap(b) }, }; Option<HeapArray<u8>>::None }
fn main() -> unit { unit }
