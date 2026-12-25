struct Room { left: usize, other: usize }
fn f(s: span<read,usize>, t: span<read,usize>, n: usize, z: usize, c: bool) -> usize {
    let b = Room { left: n, other: z };
    let x1 = len(s);
    if (n >= len(s)) { return usize(77); } else { unit };
    let r3 = loop (p2 = usize(1)) {
        if (p2 <= n) { let x6 = len(s) - p2; let x7 = read(element(s, x6)); if (len(s) <= p2) { continue(p2 + usize(1)); } else { break p2; } } else { break p2; }
    };
    if (len(t) <= n) { return usize(77); } else { unit };
    usize(0)
}
fn main() -> unit { unit }
