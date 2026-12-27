// P3-USE-AFTER-CONSUME
fn z(n: usize) -> bool { match try_heap_array<u8>(n) { None => { false }, Some(h) => { release_heap(h); release_heap(h); true }, } }
