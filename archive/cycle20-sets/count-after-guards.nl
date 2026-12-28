struct R { used: usize }
fn f(s: span<read,u8>, w: span<write,u8>, r: ref<write,R>) -> usize {
    let a = read(r@used);
    if (a >= len(w)) { return usize(0); } else { unit };
    store(r@used, a + usize(1));
    let b = read(r@used);
    if (b >= len(w)) { return usize(0); } else { unit };
    store(r@used, b + usize(1));
    let d = read(r@used);
    if (d >= len(w)) { return usize(0); } else { unit };
    store(r@used, d + usize(1));
    let e = read(r@used);
    if (e >= len(w)) { return usize(0); } else { unit };
    store(r@used, e + usize(1));
    if (len(s) <= usize(3)) { return usize(0); } else { unit };
    if (len(s) <= usize(1)) { return usize(0); } else { unit };
    if (len(s) <= usize(2)) { return usize(0); } else { unit };
    loop (i = usize(0), c = usize(0)) {
        if (i >= len(s)) { break c; } else { unit };
        if (read(element(s, i)) == u8(9)) { continue(i + usize(1), c + usize(1)); } else { unit };
        continue(i + usize(1), c);
    }
}
