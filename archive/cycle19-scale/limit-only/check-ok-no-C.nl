struct Buf { data: HeapArray<u8>, used: usize }
fn h0(s: span<write,u8>, a: usize) -> usize {
    if (a == usize(0)) { return usize(1); } else { unit };
    let r1 = h1(s, a / usize(2));
    let d2 = loop (j3 = usize(3), nj3 = usize(0)) { if (j3 == usize(0)) { break nj3; } else { unit }; continue(j3 / { usize(10) }, nj3 + usize(1)); };
    len(s)
}
fn h1(s: span<write,u8>, a: usize) -> usize {
    if (a == usize(0)) { return usize(0); } else { unit };
    if (a == usize(0)) { return usize(0); } else { unit };
    let q4 = usize(5) % a;
    let w6 = usize(5);
    if (w6 == usize(0)) { return usize(1); } else { unit };
    let h7 = len(s) / w6;
    if (a >= w6 || len(s) >= h7) { return usize(2); } else { unit };
    let x8 = len(s) * w6 + a;
    store(element(s, x8), u8(0));
    let r9 = h0(s, a / usize(2));
    let w10 = q4;
    if (w10 == usize(0)) { return usize(1); } else { unit };
    let h11 = len(s) / w10;
    if (x8 >= w10 || usize(5) >= h11) { return usize(2); } else { unit };
    let x12 = usize(5) * w10 + x8;
    store(element(s, x12), u8(0));
    a
}
export(c) fn go(nonnull s: span<write,u8>, a: usize) -> usize {
    match try_heap_array<u8>(usize(5)) {
        None => { usize(0) },
        Some(d) => {
            let b = Buf { data: d, used: usize(0) };
            let r = loan_write(b) { |w| let v0 = h1(s, a); let v1 = h1(s, a); v1 };
            let Buf { data, used } = b;
            release_heap(data);
            r
        },
    }
}
