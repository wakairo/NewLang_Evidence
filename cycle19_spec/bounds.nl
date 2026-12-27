struct P { a: u32, b: u32, c: u32 }
export(c) fn l4(nonnull s: span<read,u32>) -> usize { len(s) }
export(c) fn h12(n: usize) -> usize { match try_heap_array<P>(n) { None => { usize(7) }, Some(b) => { release_heap(b); usize(1) }, } }
