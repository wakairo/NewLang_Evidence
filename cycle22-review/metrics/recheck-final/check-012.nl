struct Buf { data: HeapArray<u8>, used: usize }
fn h0(s: span<write,u8>, a: usize, b: ref<write,Buf>) -> usize {
    let l4 = len(array_span(b@data));
    if (l4 > usize(40)) { return usize(4); } else { unit };
    match try_heap_array<u8>(l4 + l4) { None => { return usize(5); }, Some(n3) => { loan_write(n3) { |wn3| let tn3 = array_span(wn3); let fn3 = array_span(b@data); loop (j6 = usize(0)) { if (j6 >= len(fn3)) { break unit; } else { unit }; store(element(tn3, j6), read(element(fn3, j6))); continue(j6 + usize(1)); } }; let o5 = replace(b@data, n3); release_heap(o5); }, };
    let l10 = len(array_span(b@data));
    if (l10 > usize(40)) { return usize(4); } else { unit };
    match try_heap_array<u8>(l10 + l10) { None => { return usize(5); }, Some(n9) => { loan_write(n9) { |wn9| let tn9 = array_span(wn9); let fn9 = array_span(b@data); loop (j12 = usize(0)) { if (j12 >= len(fn9)) { break unit; } else { unit }; store(element(tn9, j12), read(element(fn9, j12))); continue(j12 + usize(1)); } }; let o11 = replace(b@data, n9); release_heap(o11); }, };
    l4
}
fn h1(s: span<write,u8>, a: usize, b: ref<write,Buf>) -> usize {
    let l16 = len(array_span(b@data));
    if (l16 > usize(40)) { return usize(4); } else { unit };
    match try_heap_array<u8>(l16 + usize(1)) { None => { return usize(5); }, Some(n15) => { loan_write(n15) { |wn15| let tn15 = array_span(wn15); let fn15 = array_span(b@data); loop (j18 = usize(0)) { if (j18 >= len(fn15)) { break unit; } else { unit }; store(element(tn15, j18), read(element(fn15, j18))); continue(j18 + usize(1)); } }; let o17 = replace(b@data, n15); release_heap(o17); }, };
    let d19 = loop (j20 = usize(8), nj20 = usize(0)) { if (j20 == usize(0)) { break nj20; } else { unit }; continue(j20 / { usize(1) }, nj20 + usize(1)); };
    len(s)
}
fn h2(s: span<write,u8>, a: usize) -> usize {
    let x21 = usize(0) / usize(4);
    x21
}
export(c) fn go(nonnull s: span<write,u8>, a: usize) -> usize {
    match try_heap_array<u8>(usize(0)) {
        None => { usize(0) },
        Some(d) => {
            let b = Buf { data: d, used: usize(0) };
            let r = loan_write(b) { |w| let v0 = h2(s, a); let v1 = h2(s, a); let v2 = h2(s, a); v2 };
            let Buf { data, used } = b;
            release_heap(data);
            r
        },
    }
}
