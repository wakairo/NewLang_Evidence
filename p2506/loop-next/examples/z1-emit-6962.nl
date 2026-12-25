struct Room { left: usize, other: usize }
fn f(s: span<read,usize>, t: span<read,usize>, n: usize, z: usize, c: bool) -> usize {
    let b = Room { left: n, other: z };
    if (n > len(s)) { return usize(77); } else { unit };
    let oy8 = Option<usize>::Some(n); let y8 = match oy8 { None => { usize(0) }, Some(wy8) => { let y9 = if (c) { let r4 = loop (p1 = len(s), p2 = usize(0), p3 = usize(1)) {
        if (p3 < len(s)) { let x7 = read(element(s, p2)); if (len(s) != p2) { continue(p1 - usize(1), p2 + usize(1), p3 + usize(1)); } else { continue(p1 - usize(1), p2 + usize(1), p3 + usize(1)); } } else { break p1; }
    }; r4 } else { return usize(76); }; y9 }, };
    let y11 = if (n < len(s)) { let x10 = len(s) - y8; x10 } else { usize(0) };
    let x12 = len(s) - y8;
    usize(0)
}
fn main() -> unit { unit }
