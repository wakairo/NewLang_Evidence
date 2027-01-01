struct Claim { data: HeapArray<u8>, seal: u8 }
fn shut(c: Claim) -> u8 { let Claim { data, seal } = c; release_heap(data); seal }
fn choose(a: Claim, b: Claim, p: bool) -> Claim { if (p) { let x = shut(b); a } else { let y = shut(a); b } }
export(c) fn go(i: u8) -> u8 { match try_heap_array<u8>(usize(8)) { None => { u8(0) }, Some(h) => { match try_heap_array<u8>(usize(4)) { None => { release_heap(h); u8(0) }, Some(g) => { let a = Claim { data: h, seal: u8(5) }; let b = Claim { data: g, seal: u8(6) }; let k = choose(a, b, i < u8(3)); let n = shut(k); n + u8(249) }, } }, } }
