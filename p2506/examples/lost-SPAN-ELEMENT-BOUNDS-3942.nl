struct Room { left: usize, other: usize }
fn f(s: span<read,usize>, t: span<read,usize>, n: usize, z: usize, c: bool) -> usize {
    let b = Room { left: n, other: z };
    let x1 = b@left;
    if (x1 == n) { return usize(77); } else { unit };
    let r3 = loop (p2 = n) {
        if (p2 < len(s)) { let x6 = read(element(s, p2)); loan_write(b@left) { |w| store(w, usize(1)) }; if (len(s) >= z) { continue(p2); } else { break p2; } } else { break p2; }
    };
    usize(0)
}
fn main() -> unit { unit }
// None
// /tmp/tmpmx9za2k0/x.nl:7:42-7:56: error(precision)[SPAN-ELEMENT-BOUNDS]: element needs an index below the span length
// 