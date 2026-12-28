fn h0(s: span<write,u8>, a: usize) -> usize {
    let c6 = loop (j7 = usize(0), nj7 = usize(0)) { if (j7 >= len(s)) { break nj7; } else { unit }; let mj7 = if (read(element(s, j7)) == u8(3)) { nj7 + usize(1) } else { nj7 }; continue(j7 + usize(1), mj7); };
    let x8 = len(s) - c6;
    let w9 = x8;
    if (w9 == usize(0)) { return len(s); } else { unit };
    let h10 = len(s) / w9;
    if (len(s) >= w9 || x8 >= h10) { return w9; } else { unit };
    let x11 = x8 * w9;
    store(element(s, x11), u8(1));
    x11
}
fn h1(s: span<write,u8>, a: usize) -> usize {
    let p13 = loop (lj14 = usize(0), hj14 = len(s)) { if (lj14 >= hj14) { break lj14; } else { unit }; let mj14 = lj14 + { hj14 - lj14 } / usize(2); if (read(element(s, mj14)) < u8(1)) { continue(mj14 + usize(1), hj14); } else { continue(lj14, mj14); } };
    let w15 = p13;
    if (w15 == usize(0)) { return len(s); } else { unit };
    let h16 = len(s) / w15;
    if (p13 >= h16 || a >= w15) { return w15; } else { unit };
    let x17 = w15 * p13 + a;
    store(element(s, x17), u8(1));
    let z1 = h0(s, a);
    a
}
fn main() -> unit { unit }
