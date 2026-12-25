struct Room { left: usize, other: usize }
fn f(s: span<read,usize>, t: span<read,usize>, n: usize, z: usize, c: bool) -> usize {
    let b = Room { left: n, other: z };
    if (usize(1) <= len(s)) { return usize(77); } else { unit };
    let r2 = loop (p1 = len(t)) {
        let x3 = if (z < len(s)) { usize(1) } else { n };
        let x4 = b@left;
        break z;
    };
    if (r2 != n) { return usize(77); } else { unit };
    let y6 = if (len(s) > r2) { let x5 = read(element(s, r2)); x5 } else { usize(0) };
    usize(0)
}
fn main() -> unit { unit }
