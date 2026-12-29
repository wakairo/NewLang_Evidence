struct Buf { data: HeapArray<u8>, used: usize }
fn h0(s: span<write,u8>, a: usize) -> usize {
    let c1 = loop (j2 = usize(0), nj2 = usize(0)) { if (j2 >= len(s)) { break nj2; } else { unit }; let mj2 = if (read(element(s, j2)) == u8(3)) { nj2 + usize(2) } else { nj2 }; continue(j2 + usize(1), mj2); };
    if (c1 == usize(0)) { return usize(3); } else { unit };
    store(element(s, c1 - usize(1)), u8(3));
    let x3 = usize(8) / usize(2);
    c1
}
fn h1(s: span<write,u8>, a: usize, b: ref<write,Buf>) -> usize {
    let c4 = loop (j5 = usize(0), nj5 = usize(0)) { if (j5 >= len(s)) { break nj5; } else { unit }; if (read(element(s, j5)) == u8(3)) { continue(j5 + usize(1), nj5 + usize(1)); } else { continue(j5 + usize(1), nj5); } };
    if (c4 < len(s)) { store(element(s, c4), u8(2)); } else { unit };
    let p6 = loop (lj7 = usize(0), hj7 = len(s)) { if (lj7 >= hj7) { break lj7; } else { unit }; let mj7 = lj7 + { hj7 - lj7 } / usize(2); if (read(element(s, mj7)) < u8(1)) { continue(mj7 + usize(1), hj7); } else { continue(lj7, mj7); } };
    if (p6 < len(s)) { store(element(s, p6), u8(3)); } else { unit };
    len(s)
}
export(c) fn go(nonnull s: span<write,u8>, a: usize) -> usize {
    match try_heap_array<u8>(usize(5)) {
        None => { usize(0) },
        Some(d) => {
            let b = Buf { data: d, used: usize(0) };
            let r = loan_write(b) { |w| let v0 = h1(s, a, w); let v1 = h1(s, v0, w); let v2 = h1(s, usize(2), w); v2 };
            let Buf { data, used } = b;
            release_heap(data);
            r
        },
    }
}
