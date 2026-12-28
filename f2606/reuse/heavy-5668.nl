fn h0(s: span<write,u8>, a: usize) -> usize {
    let c1 = loop (j2 = usize(0), nj2 = usize(0)) { if (j2 >= len(s)) { break nj2; } else { unit }; let mj2 = if (read(element(s, j2)) == u8(1)) { nj2 + usize(1) } else { nj2 }; continue(j2 + usize(1), mj2); };
    let x3 = len(s) - c1;
    let c4 = loop (j5 = usize(1), nj5 = usize(0)) { if (j5 >= len(s)) { break nj5; } else { unit }; if (read(element(s, j5)) == u8(1)) { continue(j5 + usize(1), nj5 + usize(1)); } else { continue(j5 + usize(1), nj5); } };
    let x6 = len(s) - c4;
    let w7 = c4;
    if (w7 == usize(0)) { return c4; } else { unit };
    let h8 = len(s) / w7;
    if (x6 >= h8 || c4 >= w7) { return c4; } else { unit };
    let x9 = w7 * x6 + c4;
    store(element(s, x9), u8(1));
    let c10 = loop (j11 = usize(0), nj11 = usize(1)) { if (j11 >= len(s)) { break nj11; } else { unit }; if (read(element(s, j11)) == u8(0)) { continue(j11 + usize(1), nj11 + usize(1)); } else { continue(j11 + usize(1), nj11); } };
    if (c10 <= len(s)) { store(element(s, c10), u8(3)); } else { unit };
    h8
}
fn h1(s: span<write,u8>, a: usize) -> usize {
    let p13 = loop (lj14 = usize(0), hj14 = len(s)) { if (lj14 >= hj14) { break lj14; } else { unit }; let mj14 = lj14 + { hj14 - lj14 } / usize(2); if (read(element(s, mj14)) < u8(2)) { continue(mj14 + usize(1), hj14); } else { continue(lj14, mj14); } };
    let w15 = a;
    if (w15 == usize(0)) { return usize(1); } else { unit };
    let h16 = len(s) / w15;
    if (p13 >= h16 || a >= w15) { return a; } else { unit };
    let x17 = p13 * w15 + a;
    store(element(s, x17), u8(1));
    let z1 = h0(s, a);
    p13
}
fn main() -> unit { unit }
