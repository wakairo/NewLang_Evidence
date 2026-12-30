sum Grown { Same(HeapArray<u8>), More(HeapArray<u8>), }
fn grow(old: HeapArray<u8>, want: usize) -> Grown {
    match try_heap_array<u8>(want) { None => { Grown::Same(old) }, Some(fresh) => { release_heap(old); Grown::More(fresh) }, }
}
