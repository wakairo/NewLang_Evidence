// P5-SCOPE-OBLIGATION
fn z(n: usize, bad: bool) -> bool { match try_heap_array<u8>(n) { None => { false }, Some(h) => { if (bad) { return false; } else { unit }; release_heap(h); true }, } }
