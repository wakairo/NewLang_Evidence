struct Room { left: usize, other: usize }
fn f(s: span<read,usize>, t: span<read,usize>, n: usize, z: usize, c: bool) -> usize {
    let b = Room { left: n, other: z };
    if (len(s) == usize(0)) { return usize(77); } else { unit };
    let y6 = { let y7 = if (n < len(s)) { let r2 = loop (p1 = n) {
        if (p1 < n) { let x5 = b@other; if (x5 == len(s)) { continue(p1 + usize(1)); } else { continue(p1 + usize(1)); } } else { break p1; }
    }; r2 } else { return usize(76); }; y7 };
    if (len(s) > y6) { return usize(77); } else { unit };
    let x8 = read(element(s, y6));
    usize(0)
}
fn main() -> unit { unit }
