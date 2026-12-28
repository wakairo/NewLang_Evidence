fn h0(s: span<write,u8>, a: usize) -> usize {
    let d2 = loop (j3 = usize(5), nj3 = usize(0)) { if (j3 == usize(0)) { break nj3; } else { unit }; continue(j3 / { usize(2) }, nj3 + usize(1)); };
    let w4 = d2;
    if (w4 == usize(0)) { return len(s); } else { unit };
    let h5 = len(s) / w4;
    if (len(s) >= w4 || d2 >= h5) { return len(s); } else { unit };
    let x6 = d2 * w4 + len(s);
    store(element(s, x6), u8(1));
    x6
}
fn h1(s: span<write,u8>, a: usize) -> usize {
    let c7 = loop (j8 = usize(0), nj8 = usize(0)) { if (j8 >= len(s)) { break nj8; } else { unit }; if (read(element(s, j8)) == u8(1)) { continue(j8 + usize(1), nj8 + usize(1)); } else { continue(j8 + usize(1), nj8); } };
    let x9 = len(s) - c7;
    let w10 = x9;
    if (w10 == usize(0)) { return len(s); } else { unit };
    let h11 = len(s) / w10;
    if (x9 >= h11 || x9 >= w10) { return x9; } else { unit };
    let x12 = x9 * w10;
    store(element(s, x12), u8(1));
    x12
}
fn h2(s: span<write,u8>, a: usize) -> usize {
    let d13 = loop (j14 = len(s), nj14 = usize(1)) { if (j14 == usize(0)) { break nj14; } else { unit }; continue(j14 / { usize(10) }, nj14 + usize(1)); };
    let w15 = d13;
    if (w15 == usize(0)) { return d13; } else { unit };
    let h16 = len(s) / w15;
    if (d13 >= w15) { return w15; } else { unit };
    let x17 = d13 * w15;
    store(element(s, x17), u8(1));
    let z2 = h1(s, a);
    h16
}
fn main() -> unit { unit }
