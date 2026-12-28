fn h0(s: span<write,u8>, a: usize) -> usize {
    let c4 = loop (j5 = usize(0), nj5 = usize(0)) { if (j5 >= len(s)) { break nj5; } else { unit }; let mj5 = if (read(element(s, j5)) == u8(2)) { nj5 + usize(1) } else { nj5 }; continue(j5 + usize(1), mj5); };
    if (c4 == usize(0)) { return usize(3); } else { unit };
    store(element(s, c4 - usize(1)), u8(2));
    let w6 = c4;
    if (w6 == usize(0)) { return usize(1); } else { unit };
    let h7 = len(s) / w6;
    if (c4 >= w6 || c4 >= h7) { return w6; } else { unit };
    let x8 = w6 * c4 + c4;
    store(element(s, x8), u8(1));
    if (usize(8) < len(s)) { store(element(s, usize(8)), u8(3)); } else { unit };
    len(s)
}
fn h1(s: span<write,u8>, a: usize) -> usize {
    let p9 = loop (lj10 = usize(0), hj10 = len(s)) { if (lj10 >= hj10) { break lj10; } else { unit }; let mj10 = lj10 + { hj10 - lj10 } / usize(2); if (read(element(s, mj10)) < u8(3)) { continue(mj10 + usize(1), hj10); } else { continue(lj10, mj10); } };
    let w11 = p9;
    if (w11 == usize(0)) { return len(s); } else { unit };
    let h12 = len(s) / w11;
    if (p9 >= h12 || a >= w11) { return a; } else { unit };
    let x13 = w11 * p9 + a;
    store(element(s, x13), u8(1));
    let z1 = h0(s, len(s));
    a
}
fn main() -> unit { unit }
