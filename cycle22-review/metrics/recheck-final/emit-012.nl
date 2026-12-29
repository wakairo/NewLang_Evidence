fn f(s: span<write,u8>, a: usize, b: usize) -> usize {
    let c0 = loop (j = usize(0), n = usize(0)) { if (j >= len(s)) { break n; } else { unit }; let m = if (read(element(s, j)) == u8(8)) { n + usize(1) } else { n }; continue(j + usize(1), m); };
    let w0 = c0;
    if (w0 == usize(0)) { return usize(8); } else { unit };
    let h0 = len(s) / w0;
    if (c0 >= h0 || a >= w0) { return usize(1); } else { unit };
    let x0 = a + c0 * w0;
    store(element(s, x0), u8(2));
    if (b > usize(0) && a < b && b <= len(s)) { if (read(element(s, a)) == u8(2)) { return a; } else { unit }; } else { unit };
    let d2 = if (b == usize(0)) { usize(1) } else { b };
    let e2 = len(s) / d2;
    if (e2 == usize(1)) { return e2; } else { unit };
    let d3 = if (b == usize(0)) { usize(4) } else { b };
    let e3 = len(s) / d3;
    if (e3 == usize(4)) { return e3; } else { unit };
    let y4 = if (a < b) { b - a } else { a - b };
    if (y4 < len(s)) { store(element(s, y4), u8(6)); } else { unit };
    let d5 = if (b == usize(0)) { usize(6) } else { b };
    let e5 = len(s) / d5;
    if (e5 == usize(6)) { return e5; } else { unit };
    let c6 = loop (j = usize(0), n = usize(0)) { if (j >= len(s)) { break n; } else { unit }; let m = if (read(element(s, j)) == u8(2)) { n + usize(1) } else { n }; continue(j + usize(1), m); };
    let w6 = c6;
    if (w6 == usize(0)) { return usize(4); } else { unit };
    let h6 = len(s) / w6;
    if (a >= w6 || c6 >= h6) { return usize(4); } else { unit };
    let x6 = c6 * w6 + a;
    store(element(s, x6), u8(2));
    x0
}
fn main() -> unit { unit }
