fn f(s: span<write,u8>, a: usize, b: usize) -> usize {
    let c0 = loop (j = usize(0), n = usize(0)) { if (j >= len(s)) { break n; } else { unit }; let m = if (read(element(s, j)) == u8(4)) { n + usize(1) } else { n }; continue(j + usize(1), m); };
    let w0 = c0;
    if (w0 == usize(0)) { return usize(4); } else { unit };
    let h0 = len(s) / w0;
    if (a >= w0 || c0 >= h0) { return usize(0); } else { unit };
    let x0 = a + c0 * w0;
    store(element(s, x0), u8(2));
    let c1 = loop (j = usize(0), n = usize(0)) { if (j >= len(s)) { break n; } else { unit }; let m = if (read(element(s, j)) == u8(7)) { n + usize(1) } else { n }; continue(j + usize(1), m); };
    let w1 = c1;
    if (w1 == usize(0)) { return usize(3); } else { unit };
    let h1 = len(s) / w1;
    if (a >= w1 || c1 >= h1) { return usize(8); } else { unit };
    let x1 = w1 * c1 + a;
    store(element(s, x1), u8(1));
    let c2 = loop (j = usize(0), n = usize(0)) { if (j >= len(s)) { break n; } else { unit }; let m = if (read(element(s, j)) == u8(7)) { n + usize(1) } else { n }; continue(j + usize(1), m); };
    let w2 = c2;
    if (w2 == usize(0)) { return usize(5); } else { unit };
    let h2 = len(s) / w2;
    if (c2 >= h2 || a >= w2) { return usize(3); } else { unit };
    let x2 = w2 * c2 + a;
    if (read(element(s, x2)) == u8(0)) { return x2; } else { unit };
    x0
}
fn main() -> unit { unit }
