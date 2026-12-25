struct Room { left: usize, other: usize }
fn f(s: span<read,usize>, t: span<read,usize>, n: usize, z: usize, c: bool) -> usize {
    let b = Room { left: n, other: z };
    let x1 = b@other;
    let r3 = loop (p2 = n) {
        if (len(s) > n) { if (z > n) { let x4 = len(s); if (n < z) { break z; } else { let x5 = len(t); continue(p2); } } else { break x1; } } else { if (x1 != len(t)) { return usize(77); } else { unit }; loan_write(b@left) { |w| store(w, n) }; if (usize(0) < len(s)) { continue(n); } else { let x8 = len(s); if (x8 <= len(s)) { continue(p2); } else { continue(p2); } } }
    };
    if (n <= z) { return usize(77); } else { unit };
    let y10 = if (r3 < z) { let x9 = read(element(s, n)); x9 } else { usize(0) };
    usize(0)
}
fn main() -> unit { unit }
// None
// /tmp/tmplnydui5d/x.nl:9:43-9:56: error(precision)[SPAN-ELEMENT-BOUNDS]: element needs an index below the span length
// 