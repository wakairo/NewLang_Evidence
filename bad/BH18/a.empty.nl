sum Out { View(span<read,u8>), Zero, }
fn bad(d: HeapArray<u8>, ready: bool) -> bool {
    release_heap(d);
    true
}
fn main() -> unit { unit }
