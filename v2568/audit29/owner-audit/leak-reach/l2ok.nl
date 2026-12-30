struct Index { p: HeapArray<u8>, r: HeapArray<u8> }
fn grow(i: ref<write,Index>) -> bool {
    match try_heap_array<u8>(usize(32)) { None => { false }, Some(a) => {
        match try_heap_array<u8>(usize(16)) { None => { release_heap(a); false }, Some(b) => {
            let old_p = replace(i@p, a);
            let old_r = replace(i@r, b);
            release_heap(old_r); release_heap(old_p);
            true
        }, } }, }
}
fn main() -> unit { unit }
