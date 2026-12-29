struct Pile { data: HeapArray<u8>, used: usize }
fn main() -> unit {
    match try_heap_array<u8>(usize(8)) {
        None => { unit },
        Some(first) => {
            let final = loop (a = first, i = usize(0)) {
                if (i < usize(3)) { continue(a, i + usize(1)); }
                else { break a; }
            };
            release_heap(final)
        },
    }
}
