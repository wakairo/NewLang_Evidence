// HEAP-ARRAY-LOOP-PARAMETER
fn z(n: usize) -> unit { match try_heap_array<u8>(n) { None => { unit }, Some(h) => { loop (a = h, i = usize(0)) { if (i > usize(3)) { release_heap(a); return unit; } else { unit }; release_heap(a); match try_heap_array<u8>(n) { None => { return unit; }, Some(b) => { continue(b, i + usize(1)); }, } } }, } }
