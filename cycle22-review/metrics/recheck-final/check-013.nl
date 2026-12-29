struct Buf { data: HeapArray<u8>, used: usize }
fn h0(s: span<write,u8>, a: usize, b: ref<write,Buf>) -> usize {
    let l4 = len(array_span(b@data));
    if (l4 > usize(40)) { return usize(4); } else { unit };
    match try_heap_array<u8>(l4 + usize(1)) { None => { return usize(5); }, Some(n3) => { loan_write(n3) { |wn3| let tn3 = array_span(wn3); let fn3 = array_span(b@data); loop (j6 = usize(0)) { if (j6 >= len(fn3)) { break unit; } else { unit }; store(element(tn3, j6), read(element(fn3, j6))); continue(j6 + usize(1)); } }; let o5 = replace(b@data, n3); release_heap(o5); }, };
    let l10 = len(array_span(b@data));
    if (l10 > usize(40)) { return usize(4); } else { unit };
    match try_heap_array<u8>(l10 + usize(4)) { None => { return usize(5); }, Some(n9) => { loan_write(n9) { |wn9| let tn9 = array_span(wn9); let fn9 = array_span(b@data); loop (j12 = usize(0)) { if (j12 >= len(fn9)) { break unit; } else { unit }; store(element(tn9, j12), read(element(fn9, j12))); continue(j12 + usize(1)); } }; let o11 = replace(b@data, n9); release_heap(o11); }, };
    l10
}
fn h1(s: span<write,u8>, a: usize, b: ref<write,Buf>) -> usize {
    let r13 = h0(s, a, b);
    let r14 = h0(s, a, b);
    let r15 = h0(s, r14, b);
    if (r13 > len(s)) { return usize(0); } else { unit };
    let p16 = loop (lj17 = usize(0), hj17 = r13) { if (lj17 >= hj17) { break lj17; } else { unit }; let mj17 = lj17 + { hj17 - lj17 } / usize(2); if (read(element(s, mj17)) < u8(2)) { continue(mj17 + usize(1), hj17); } else { continue(lj17, mj17); } };
    if (p16 < len(s)) { store(element(s, p16), u8(1)); } else { unit };
    r15
}
export(c) fn go(nonnull s: span<write,u8>, a: usize) -> usize {
    match try_heap_array<u8>(usize(0)) {
        None => { usize(0) },
        Some(d) => {
            let b = Buf { data: d, used: usize(0) };
            let r = loan_write(b) { |w| let v0 = h1(s, a, w); let v1 = h1(s, v0 / usize(2), w); v1 };
            let Buf { data, used } = b;
            release_heap(data);
            r
        },
    }
}
