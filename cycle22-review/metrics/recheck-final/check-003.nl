struct Buf { data: HeapArray<u8>, used: usize }
fn h0(s: span<write,u8>, a: usize) -> usize {
    if (a == usize(0)) { return usize(1); } else { unit };
    let c1 = loop (j2 = usize(1), nj2 = usize(0)) { if (j2 >= len(s)) { break nj2; } else { unit }; let mj2 = if (read(element(s, j2)) == u8(3)) { nj2 + usize(2) } else { nj2 }; continue(j2 + usize(1), mj2); };
    unit;
    store(element(s, c1 - usize(1)), u8(3));
    let r3 = h0(s, a - usize(1));
    c1
}
export(c) fn go(nonnull s: span<write,u8>, a: usize) -> usize {
    match try_heap_array<u8>(usize(2)) {
        None => { usize(0) },
        Some(d) => {
            let b = Buf { data: d, used: usize(0) };
            let r = loan_write(b) { |w| let v0 = h0(s, a); let v1 = h0(s, v0 / usize(2)); let v2 = h0(s, v1 / usize(2)); v2 };
            let Buf { data, used } = b;
            release_heap(data);
            r
        },
    }
}
