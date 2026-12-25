struct Room { left: usize, other: usize }
fn f(s: span<read,usize>, t: span<read,usize>, n: usize, z: usize, c: bool) -> usize {
    let b = Room { left: n, other: z };
    let x1 = b@left;
    if (len(s) >= n) { return usize(77); } else { unit };
    let r5 = loop (p2 = usize(0), p3 = n, p4 = len(s)) {
        loan_write(b@left) { |w| store(w, x1) };
        if (p3 <= n) { return usize(77); } else { unit };
        if (p4 >= usize(1)) { let x8 = if (p4 <= z) { p4 } else { p4 }; loan_write(b@left) { |w| store(w, usize(1)) }; continue(p2 + usize(1), p3 - usize(1), p4 - usize(1)); } else { continue(p2 + usize(1), p3 - usize(1), p4 - usize(1)); }
    };
    let y11 = if (n < len(s)) { let x10 = read(element(s, r5)); x10 } else { usize(0) };
    let x12 = read(element(s, x1));
    let oy19 = Option<usize>::Some(n); let y19 = match oy19 { None => { usize(0) }, Some(wy19) => { let r15 = loop (p13 = usize(1), p14 = usize(0)) {
        if (p13 < len(s)) { let x18 = read(element(s, p13)); continue(p13 + usize(1), p14 + usize(1)); } else { break p13; }
    }; r15 }, };
    let y21 = if (y19 < len(s)) { let x20 = len(s) - y19; x20 } else { usize(0) };
    let x22 = len(s) - y19;
    let x23 = read(element(t, x22));
    usize(0)
}
fn main() -> unit { unit }
