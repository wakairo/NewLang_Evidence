struct T { data: HeapArray<u8>, used: usize, k: usize }
fn least(a: usize, b: usize) -> usize { if (a < b) { a } else { b } }
fn wrap(a: usize, b: usize) -> usize { least(a, b) }
fn cap(a: usize) -> usize { if (a > usize(31)) { usize(31) } else { a } }
fn bump(t: ref<write,T>) -> unit { store(t@used, usize(3)); }
fn use1(a: usize, b: usize) -> usize { b - wrap(a, b) }
fn use2(a: usize) -> usize { cap(a) * usize(1000) }
fn use3(t: ref<write,T>) -> usize { let s = array_span(t@data); bump(t); len(s) }
fn use4(t: ref<write,T>) -> usize { let o = read(t@k); if (o > usize(5)) { return o; } else { unit }; bump(t); read(t@k) * usize(1000) }
fn use5(a: usize) -> usize { let x = cap(usize(3)); x * usize(100000000000000000) }
