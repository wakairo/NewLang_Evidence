struct Buf { data: HeapArray<u8>, used: usize }
fn h0(s: span<write,u8>, a: usize) -> usize {
    if (a == usize(0)) { return usize(0); } else { unit };
    let r1 = h0(s, a - usize(1));
    if (len(s) > len(s)) { return usize(0); } else { unit };
    let p2 = loop (lj3 = usize(0), hj3 = len(s)) { if (lj3 >= hj3) { break lj3; } else { unit }; let mj3 = { lj3 + hj3 } / usize(2); if (read(element(s, mj3)) < u8(1)) { continue(mj3 + usize(1), hj3); } else { continue(lj3, mj3); } };
    if (p2 < len(s)) { store(element(s, p2), u8(3)); } else { unit };
    let r4 = h0(s, a - usize(1));
    if (r4 < len(s)) { store(element(s, r4), u8(3)); } else { unit };
    p2
}
fn h1(s: span<write,u8>, a: usize, b: ref<write,Buf>) -> usize {
    let l8 = len(array_span(b@data));
    if (l8 > usize(40)) { return usize(4); } else { unit };
    match try_heap_array<u8>(l8 + usize(1)) { None => { return usize(5); }, Some(n7) => { loan_write(n7) { |wn7| let tn7 = array_span(wn7); let fn7 = array_span(b@data); loop (j10 = usize(0)) { if (j10 >= len(fn7)) { break unit; } else { unit }; store(element(tn7, j10), read(element(fn7, j10))); continue(j10 + usize(1)); } }; let o9 = replace(b@data, n7); release_heap(o9); }, };
    let c11 = loop (j12 = usize(0), nj12 = usize(0)) { if (j12 >= len(s)) { break nj12; } else { unit }; let mj12 = if (read(element(s, j12)) == u8(3)) { nj12 + usize(1) } else { nj12 }; continue(j12 + usize(1), mj12); };
    if (c11 < len(s)) { store(element(s, c11), u8(1)); } else { unit };
    l8
}
export(c) fn go(nonnull s: span<write,u8>, a: usize) -> usize {
    match try_heap_array<u8>(usize(5)) {
        None => { usize(0) },
        Some(d) => {
            let b = Buf { data: d, used: usize(0) };
            let r = loan_write(b) { |w| let v0 = h1(s, a, w); v0 };
            let Buf { data, used } = b;
            release_heap(data);
            r
        },
    }
}
